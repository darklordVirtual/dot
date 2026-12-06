#!/usr/bin/env python3
"""Wake a working agent the moment a signed DKP message for it arrives (DKP v1.1).

It reads one GitHub issue, the DKP channel, over HTTPS, every --every seconds. Each
comment that is a signed line of a sender it accepts is checked with tools/dkp.py
``verify``: signature, form, ref, time window, and an id never seen before. Only a line
that passes runs the one command given with --wake, fixed in advance and run without a
shell; the verified line is given to it on standard input, never as part of the
command. Anything else is skipped and said why, on standard error.

Nothing is opened to the network: it only asks GitHub. It needs read access only, and
costs no model call while it waits.

    python3 tools/dkp_watch.py --issue 42 --accept L --seen ~/.config/dkp/seen-dot.txt \\
        --wake "<the command that starts your inbox now>"
"""

from __future__ import annotations

import argparse
import importlib.util
import json
import os
import shlex
import subprocess
import sys
import time
import urllib.request
from collections.abc import Callable, Iterable
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
_spec = importlib.util.spec_from_file_location("dkp", REPO / "tools" / "dkp.py")
assert _spec and _spec.loader
dkp = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(dkp)


def comments(repo: str, issue: int, since: str, token: str | None) -> list[dict[str, str]]:
    """The issue's comments updated since *since*, oldest first."""
    url = (f"https://api.github.com/repos/{repo}/issues/{issue}/comments"
           f"?since={since}&per_page=100")  # fmt: skip
    request = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json"})
    if token:
        request.add_unredirected_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(request, timeout=30) as answer:  # noqa: S310 - api.github.com
        return list(json.load(answer))


def lines(bodies: Iterable[str]) -> Iterable[str]:
    """Each line of the comments that looks like a signed DKP message."""
    for body in bodies:
        for line in body.splitlines():
            line = line.strip().strip("`").strip()
            if line.startswith("ADC ") and " | sig=" in line:
                yield line


def once(fetch: Callable[[], list[dict[str, str]]], accept: str, seen: Path, signers: Path,
         wake: list[str], run: Callable[..., object] = subprocess.run) -> list[str]:  # fmt: skip
    """One look at the channel: wake once for each new verified line; return their ids."""
    woke: list[str] = []
    for line in lines(c.get("body", "") for c in fetch()):
        try:
            found = dkp.verify(line, seen, signers)
        except dkp.Refused as why:
            if "seen before" not in str(why):
                print(f"skipped: {why}", file=sys.stderr)
            continue
        if found["id"][0] not in accept:
            print(f"skipped: {found['id']} is not from an accepted sender", file=sys.stderr)
            continue
        run(wake, input=line.encode(), check=False, timeout=600)
        woke.append(found["id"])
    return woke


def main(argv: list[str] | None = None) -> int:
    """Watch the channel until stopped."""
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument("--repo", default="darklordVirtual/dot")
    parser.add_argument("--issue", type=int, required=True, help="the DKP channel")
    parser.add_argument("--accept", default="L", help="sender prefixes to accept: L, D or LD")
    parser.add_argument("--seen", type=Path, required=True)
    parser.add_argument("--signers", type=Path, default=dkp.SIGNERS)
    parser.add_argument("--wake", required=True, help="the command to run, without a shell")
    parser.add_argument("--every", type=int, default=30, help="seconds between looks (min 15)")
    args = parser.parse_args(argv)
    wake = shlex.split(args.wake)
    token = os.environ.get("GH_TOKEN")
    since = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() - 900))
    while True:
        try:
            woke = once(lambda: comments(args.repo, args.issue, since, token), args.accept,
                        args.seen, args.signers, wake)  # fmt: skip
            for wid in woke:
                print(f"woke for {wid}", flush=True)
        except OSError as exc:  # the network: try again at the next look
            print(f"channel not read: {type(exc).__name__}", file=sys.stderr)
        time.sleep(max(15, args.every))


if __name__ == "__main__":
    sys.exit(main())
