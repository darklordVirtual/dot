"""tools/dkp_watch.py: only a new, verified line from an accepted sender wakes the agent."""

from __future__ import annotations

import importlib.util
import shutil
import subprocess
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("dkp_watch", REPO / "tools/dkp_watch.py")
assert spec and spec.loader
watch = importlib.util.module_from_spec(spec)
spec.loader.exec_module(watch)

pytestmark = pytest.mark.skipif(shutil.which("ssh-keygen") is None, reason="needs OpenSSH")
REF = "https://github.com/darklordVirtual/dot/issues/39"


@pytest.fixture
def setup(tmp_path: Path):
    keys = {}
    for name in ("local", "other"):
        key = tmp_path / name
        subprocess.run(["ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-f", str(key)], check=True)
        keys[name] = key
    public = " ".join((tmp_path / "local.pub").read_text().split()[:2])
    signers = tmp_path / "allowed_signers"
    signers.write_text(f'claude-local namespaces="dkp" {public}\n')
    return keys, signers, tmp_path / "seen"


ME = 36493828


def test_a_verified_line_is_queued_once_and_only_from_an_approved_author(setup, tmp_path) -> None:
    keys, signers, seen = setup
    queue = tmp_path / "queue.jsonl"
    line = watch.dkp.sign(f"ADC READY L1 {REF} | ready", keys["local"])
    mine = [{"user": {"id": ME}, "body": f"```\n{line}\n```"}]
    stranger = [{"user": {"id": 1}, "body": line}]
    assert watch.once(lambda: stranger, "L", {ME}, seen, signers, queue) == []
    assert not queue.exists(), "a comment by another GitHub user is not read"
    assert watch.once(lambda: mine, "L", {ME}, seen, signers, queue) == ["L1"]
    queued = [__import__("json").loads(x) for x in queue.read_text().splitlines()]
    assert queued == [{"id": "L1", "state": "verified", "line": line}]
    assert watch.once(lambda: mine, "L", {ME}, seen, signers, queue) == [], "once only"


def test_a_wake_that_fails_is_tried_again_and_the_line_is_input_only(setup, tmp_path) -> None:
    keys, signers, seen = setup
    queue = tmp_path / "q"
    line = watch.dkp.sign(f"ADC READY L2 {REF} | ready", keys["local"])
    fetch = lambda: [{"user": {"id": ME}, "body": line}]  # noqa: E731
    calls = []

    class Done:
        def __init__(self, code: int) -> None:
            self.returncode = code

    def failing(argv, input, check, timeout):  # noqa: A002
        calls.append((argv, input))
        return Done(1)

    assert watch.once(fetch, "L", {ME}, seen, signers, queue, ["inbox-now"], failing) == []
    assert calls == [(["inbox-now"], line.encode())], "the line is input, not an argument"
    assert watch.once(fetch, "L", {ME}, seen, signers, queue, ["inbox-now"],
                      lambda *a, **k: Done(0)) == ["L2"], "not marked seen until delivered"  # fmt: skip


def test_a_forged_line_or_another_sender_is_not_queued(setup, tmp_path, capsys) -> None:
    keys, signers, seen = setup
    queue = tmp_path / "q"
    forged = watch.dkp.sign(f"ADC READY L3 {REF} | ready", keys["other"])
    fetch = lambda: [{"user": {"id": ME}, "body": forged}]  # noqa: E731
    assert watch.once(fetch, "L", {ME}, seen, signers, queue) == []
    assert "not signed by the key of claude-local" in capsys.readouterr().err
    mine = watch.dkp.sign(f"ADC READY L4 {REF} | mine", keys["local"])
    assert watch.once(lambda: [{"user": {"id": ME}, "body": mine}], "D", {ME}, seen,
                      signers, queue) == []  # fmt: skip
    assert not queue.exists()


def test_a_second_watcher_stops_instead_of_queuing_twice(tmp_path) -> None:
    seen = tmp_path / "seen"
    (tmp_path / "seen.lock").write_text("1")
    code = watch.main(["--issue", "42", "--author-id", "1", "--seen", str(seen),
                       "--queue", str(tmp_path / "q")])  # fmt: skip
    assert code == 1
