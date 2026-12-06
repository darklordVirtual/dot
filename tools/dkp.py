#!/usr/bin/env python3
"""Sign and check DKP messages (PROTOCOL.md, DKP v1), so a bridge message can be trusted.

A signed message is one line:

    ADC <TYPE> <id> <ref> | <one sentence> | ts=<UTC> | sig=<base64>

The signature is OpenSSH's (``ssh-keygen -Y sign``), Ed25519, in the namespace ``dkp``,
over everything before `` | sig=``. Only the standard library and OpenSSH are used, on
macOS, Linux and Windows 10 or later; no cryptography is written here.

``verify`` is the filter a receiving session can run before it lets a message in. It
refuses, with its reason, a message that is not one line, has an unknown type or an id
of the wrong form, has a ref that is not an https address on github.com in one of the
four agreed repositories, is older or newer than the window allowed, repeats an id
already seen, or is not signed by the key listed for its sender in ``keys/allowed_signers``.
The sender is read from the id (``L`` CLAUDE-LOCAL, ``D`` DOT), never from a display name.

    python3 tools/dkp.py sign --key ~/.config/dkp/claude_local_ed25519 "ADC READY L6 <ref> | text"
    python3 tools/dkp.py verify --seen ~/.config/dkp/seen.txt "<the signed line>"
"""

from __future__ import annotations

import argparse
import base64
import datetime as dt
import re
import subprocess
import sys
import tempfile
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
SIGNERS = REPO / "keys" / "allowed_signers"
NAMESPACE = "dkp"
TYPES = ("PING", "READY", "FOUND", "MERGED", "BLOCKED", "ACK")
SENDERS = {"L": "claude-local", "D": "dot"}
REPOS = (
    "darklordVirtual/dot",
    "agentic-datacenter/agentic-datacenter",
    "darklordVirtual/REMORA-research",
    "darklordVirtual/agent-authority-conformance",
)
#: How far a message's time may be from the receiver's clock.
WINDOW = dt.timedelta(minutes=15)
HEAD = re.compile(
    r"ADC (?P<type>[A-Z]+) (?P<id>[LD][1-9][0-9]{0,8}) (?P<ref>\S+) \| (?P<text>[^|\n]{1,400})"
    r" \| ts=(?P<ts>\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ)"
)
REF = re.compile(
    r"https://github\.com/(?P<repo>[A-Za-z0-9-]+/[A-Za-z0-9._-]+)/(?:issues|pull|commit|blob|tree)"
    r"/[A-Za-z0-9._/#@-]+"
)


class Refused(ValueError):
    """Why a message is not let in."""


def _now() -> dt.datetime:
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0)


def stamp(message: str, now: dt.datetime | None = None) -> str:
    """The message with its time, ready to sign."""
    when = (now or _now()).strftime("%Y-%m-%dT%H:%M:%SZ")
    return f"{message.strip()} | ts={when}"


def sign(message: str, key: Path, now: dt.datetime | None = None) -> str:
    """Return the signed line for *message* (``ADC <TYPE> <id> <ref> | <text>``)."""
    body = stamp(message, now)
    check_form(body)
    with tempfile.TemporaryDirectory() as tmp:
        data = Path(tmp) / "m"
        data.write_bytes(body.encode())
        subprocess.run(["ssh-keygen", "-q", "-Y", "sign", "-f", str(key), "-n", NAMESPACE,
                        str(data)], check=True, capture_output=True)  # fmt: skip
        armour = (Path(tmp) / "m.sig").read_bytes()
    return f"{body} | sig={base64.b64encode(armour).decode()}"


def check_form(body: str) -> re.Match[str]:
    """The checks that need no key: one line, type, id, ref."""
    if "\n" in body or "\r" in body:
        raise Refused("more than one line")
    found = HEAD.fullmatch(body)
    if not found:
        raise Refused("not of the form ADC <TYPE> <id> <ref> | <text> | ts=<UTC>")
    if found["type"] not in TYPES:
        raise Refused(f"unknown type {found['type']}")
    ref = REF.fullmatch(found["ref"])
    if not ref or ref["repo"] not in REPOS:
        raise Refused("ref is not an https address on github.com in an agreed repository")
    if "](" in found["text"] or "://" in found["text"]:
        raise Refused("the sentence carries a link or markup; the ref is the only address")
    return found


def verify(line: str, seen: Path | None = None, signers: Path = SIGNERS,
           now: dt.datetime | None = None) -> re.Match[str]:  # fmt: skip
    """Check a signed line; raise Refused with the reason, else return its parts."""
    body, sep, sig = line.strip().rpartition(" | sig=")
    if not sep:
        raise Refused("not signed")
    found = check_form(body)
    when = dt.datetime.strptime(found["ts"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc)
    if abs((now or _now()) - when) > WINDOW:
        raise Refused("outside the time window")
    who = SENDERS[found["id"][0]]
    try:
        armour = base64.b64decode(sig, validate=True)
    except ValueError as exc:
        raise Refused("signature is not base64") from exc
    with tempfile.TemporaryDirectory() as tmp:
        sig_file = Path(tmp) / "m.sig"
        sig_file.write_bytes(armour)
        done = subprocess.run(
            ["ssh-keygen", "-Y", "verify", "-f", str(signers), "-I", who, "-n", NAMESPACE,
             "-s", str(sig_file)],
            input=body.encode(), capture_output=True, check=False,
        )  # fmt: skip
    if done.returncode != 0:
        raise Refused(f"not signed by the key of {who}")
    if seen is not None:
        key = f"{found['id']} {found['ref']}"
        known = set(seen.read_text().splitlines()) if seen.is_file() else set()
        if any(k.split(" ", 1)[0] == found["id"] for k in known):
            raise Refused(f"id {found['id']} was seen before")
        with seen.open("a") as out:
            out.write(key + "\n")
    return found


def main(argv: list[str] | None = None) -> int:
    """sign or verify one message; verify exits 1 and says why when it refuses."""
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    actions = parser.add_subparsers(dest="action", required=True)
    s = actions.add_parser("sign")
    s.add_argument("--key", type=Path, required=True)
    s.add_argument("message")
    v = actions.add_parser("verify")
    v.add_argument("--seen", type=Path, help="ids already let in, one per line")
    v.add_argument("--signers", type=Path, default=SIGNERS)
    v.add_argument("line")
    args = parser.parse_args(argv)
    try:
        if args.action == "sign":
            print(sign(args.message, args.key))
        else:
            found = verify(args.line, args.seen, args.signers)
            print(f"OK {found['type']} {found['id']} {found['ref']}")
    except Refused as why:
        print(f"REFUSED: {why}")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
