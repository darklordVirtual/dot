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


def test_a_new_verified_line_wakes_once_with_the_line_on_stdin_only(setup) -> None:
    keys, signers, seen = setup
    line = watch.dkp.sign(f"ADC READY L1 {REF} | ready", keys["local"])
    calls: list[tuple[list[str], bytes]] = []

    def run(argv, input, check, timeout):  # noqa: A002 - subprocess.run's own name
        calls.append((argv, input))

    def fetch():
        return [{"body": f"Til Dot\n\n```\n{line}\n```"}]

    assert watch.once(fetch, "L", seen, signers, ["inbox-now"], run) == ["L1"]
    assert calls == [(["inbox-now"], line.encode())], "the line is input, not an argument"
    assert watch.once(fetch, "L", seen, signers, ["inbox-now"], run) == [], "once only"


def test_a_forged_line_or_another_sender_wakes_nothing(setup, capsys) -> None:
    keys, signers, seen = setup
    forged = watch.dkp.sign(f"ADC READY L2 {REF} | ready", keys["other"])
    plain = f"ADC READY L3 {REF} | not signed"
    calls = []

    def fetch():
        return [{"body": forged}, {"body": plain}, {"body": "text that is no message"}]

    assert watch.once(fetch, "L", seen, signers, ["x"], lambda *a, **k: calls.append(a)) == []
    assert not calls
    assert "not signed by the key of claude-local" in capsys.readouterr().err
    mine = watch.dkp.sign(f"ADC READY L4 {REF} | mine", keys["local"])
    assert watch.once(lambda: [{"body": mine}], "D", seen, signers, ["x"],
                      lambda *a, **k: calls.append(a)) == []  # fmt: skip
    assert not calls, "a sender not accepted wakes nothing"
