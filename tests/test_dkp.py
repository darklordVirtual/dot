"""tools/dkp.py: a bridge message is let in only when signed, fresh, new and well formed."""

from __future__ import annotations

import datetime as dt
import importlib.util
import shutil
import subprocess
from pathlib import Path

import pytest

REPO = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("dkp", REPO / "tools/dkp.py")
assert spec and spec.loader
dkp = importlib.util.module_from_spec(spec)
spec.loader.exec_module(dkp)

pytestmark = pytest.mark.skipif(shutil.which("ssh-keygen") is None, reason="needs OpenSSH")
REF = "https://github.com/agentic-datacenter/agentic-datacenter/pull/239"
NOW = dt.datetime(2026, 12, 6, 1, 0, tzinfo=dt.timezone.utc)


@pytest.fixture
def keys(tmp_path: Path) -> tuple[Path, Path, Path]:
    """A key for claude-local, another key, and the signers file naming the first."""
    made = []
    for name in ("mine", "other"):
        key = tmp_path / name
        subprocess.run(["ssh-keygen", "-q", "-t", "ed25519", "-N", "", "-f", str(key)], check=True)
        made.append(key)
    public = " ".join((tmp_path / "mine.pub").read_text().split()[:2])
    signers = tmp_path / "allowed_signers"
    signers.write_text(f'claude-local namespaces="dkp" {public}\n')
    return made[0], made[1], signers


def test_a_signed_message_is_let_in_once(keys, tmp_path: Path) -> None:
    mine, _, signers = keys
    line = dkp.sign(f"ADC READY L6 {REF} | three findings fixed", mine, now=NOW)
    seen = tmp_path / "seen"
    found = dkp.verify(line, seen, signers, now=NOW)
    assert (found["type"], found["id"]) == ("READY", "L6")
    with pytest.raises(dkp.Refused, match="seen before"):
        dkp.verify(line, seen, signers, now=NOW)


@pytest.mark.parametrize(
    ("change", "why"),
    [
        (lambda l: l.replace("three findings", "two findings"), "not signed by the key"),
        (lambda l: l.replace(" | sig=", " | sog="), "not signed"),
        (lambda l: l.replace("L6", "D6", 1), "not signed by the key of dot"),
    ],
)  # fmt: skip
def test_a_changed_message_or_another_sender_is_refused(keys, change, why) -> None:
    mine, _, signers = keys
    line = dkp.sign(f"ADC READY L6 {REF} | three findings fixed", mine, now=NOW)
    with pytest.raises(dkp.Refused, match=why):
        dkp.verify(change(line), None, signers, now=NOW)


def test_another_key_is_refused_and_an_old_message_too(keys) -> None:
    mine, other, signers = keys
    forged = dkp.sign(f"ADC READY L7 {REF} | looks right", other, now=NOW)
    with pytest.raises(dkp.Refused, match="not signed by the key of claude-local"):
        dkp.verify(forged, None, signers, now=NOW)
    old = dkp.sign(f"ADC PING L8 {REF} | back", mine, now=NOW - dt.timedelta(hours=1))
    with pytest.raises(dkp.Refused, match="time window"):
        dkp.verify(old, None, signers, now=NOW)


@pytest.mark.parametrize(
    ("message", "why"),
    [
        (f"ADC RUN L9 {REF} | do it", "unknown type"),
        (f"ADC READY X9 {REF} | who", "not of the form"),
        ("ADC READY L9 https://evil.example/x | look", "agreed repository"),
        ("ADC READY L9 https://github.com/someone/else/pull/1 | look", "agreed repository"),
        (f"ADC READY L9 {REF} | see [this](https://evil.example)", "link or markup"),
        (f"ADC READY L9 {REF} | two\nlines", "more than one line"),
    ],
)  # fmt: skip
def test_what_is_not_of_the_form_is_refused_before_any_key(keys, message, why) -> None:
    mine, _, _ = keys
    with pytest.raises(dkp.Refused, match=why):
        dkp.sign(message, mine, now=NOW)


def test_the_published_signers_file_names_claude_local_in_the_dkp_namespace() -> None:
    line = (REPO / "keys/allowed_signers").read_text().strip()
    assert line.startswith('claude-local namespaces="dkp" ssh-ed25519 ')
    assert "PRIVATE" not in line
