#!/usr/bin/env python3
"""Queue, and optionally wake on, each signed DKP message from the channel (DKP v1.1).

It reads one GitHub issue, the DKP channel, over HTTPS, every --every seconds. Each
comment that is a signed line of a sender it accepts is checked with tools/dkp.py
``verify``: signature, form, ref, time window, and an id never seen before. Only a line
that passes runs the one command given with --wake, fixed in advance and run without a
shell; the verified line is given to it on standard input, never as part of the
command. Anything else is skipped and said why, on standard error.

Nothing is opened to the network: it only asks GitHub. It needs read access only, and
costs no model call while it waits.

    python3 tools/dkp_watch.py --issue 42 --accept L --author-id <GitHub user id> \\
        --seen ~/.config/dkp/seen-dot.txt --queue ~/.config/dkp/queue.jsonl

First a reading queue (review in dot#39): each verified line is written to --queue as
``verified``; the agent reads it, and marks ``reserved`` and ``delivered`` itself.
--wake, a fixed command run on each, comes only once the owner has approved it.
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


def lines(comments_: Iterable[dict], author_ids: set[int]) -> Iterable[str]:
    """Each line of the comments of an approved author that looks like a signed message.

    The author is GitHub's numeric user id of the comment, not a name in the text
    (review in dot#39).
    """
    for comment in comments_:
        if int((comment.get("user") or {}).get("id") or 0) not in author_ids:
            continue
        for line in str(comment.get("body", "")).splitlines():
            line = line.strip().strip("`").strip()
            if line.startswith("ADC ") and " | sig=" in line:
                yield line


def _seen(path: Path) -> set[str]:
    return {line.split(" ", 1)[0] for line in path.read_text().splitlines()} if path.is_file() else set()


def once(fetch: Callable[[], list[dict]], accept: str, author_ids: set[int], seen: Path,
         signers: Path, queue: Path, wake: list[str] | None = None,
         run: Callable[..., object] = subprocess.run) -> list[str]:  # fmt: skip
    """One look at the channel. Each new verified line goes into *queue* as ``verified``;
    with *wake*, the fixed command is also run, the line on its standard input. An id is
    marked seen only once the line is in the queue (and, with *wake*, the command exited
    0), so a failed delivery is tried again at the next look."""
    done: list[str] = []
    for line in lines(fetch(), author_ids):
        head = line.split(" ", 3)
        if len(head) < 3 or head[2] in _seen(seen):
            continue
        try:
            found = dkp.verify(line, None, signers)
        except dkp.Refused as why:
            print(f"skipped: {why}", file=sys.stderr)
            continue
        if found["id"][0] not in accept:
            print(f"skipped: {found['id']} is not from an accepted sender", file=sys.stderr)
            continue
        with queue.open("a", encoding="utf-8") as out:
            out.write(json.dumps({"id": found["id"], "state": "verified", "line": line}) + "\n")
        if wake is not None:
            result = run(wake, input=line.encode(), check=False, timeout=600)
            if getattr(result, "returncode", 0) != 0:
                print(f"wake failed for {found['id']}; tried again next look", file=sys.stderr)
                continue
        with seen.open("a", encoding="utf-8") as out:
            out.write(f"{found['id']} {found['ref']}\n")
        done.append(found["id"])
    return done


def main(argv: list[str] | None = None) -> int:
    """Watch the channel until stopped."""
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    parser.add_argument("--repo", default="darklordVirtual/dot")
    parser.add_argument("--issue", type=int, required=True, help="the DKP channel")
    parser.add_argument("--accept", default="L", help="sender prefixes to accept: L, D or LD")
    parser.add_argument("--seen", type=Path, required=True)
    parser.add_argument("--signers", type=Path, default=dkp.SIGNERS)
    parser.add_argument("--author-id", type=int, action="append", required=True,
                        help="GitHub user id whose comments count (repeat for more)")
    parser.add_argument("--queue", type=Path, required=True,
                        help="verified lines, one JSON object each: id, state, line")
    parser.add_argument("--wake", help="optional: a fixed command to run, without a shell")
    parser.add_argument("--every", type=int, default=30, help="seconds between looks (min 15)")
    args = parser.parse_args(argv)
    wake = shlex.split(args.wake) if args.wake else None
    # One instance only, on every system: the lock is made with O_EXCL, so a second run
    # stops instead of queuing the same line twice (review in dot#39).
    lock = args.seen.with_suffix(args.seen.suffix + ".lock")
    try:
        fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    except FileExistsError:
        print(f"another watcher holds {lock}; remove it only if none runs", file=sys.stderr)
        return 1
    os.write(fd, str(os.getpid()).encode())
    os.close(fd)
    token = os.environ.get("GH_TOKEN")
    since = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() - 900))
    while True:
        try:
            got = once(lambda: comments(args.repo, args.issue, since, token), args.accept,
                       set(args.author_id), args.seen, args.signers, args.queue, wake)  # fmt: skip
            for wid in got:
                print(f"queued {wid}", flush=True)
        except OSError as exc:  # the network: try again at the next look
            print(f"channel not read: {type(exc).__name__}", file=sys.stderr)
        try:
            time.sleep(max(15, args.every))
        except KeyboardInterrupt:
            lock.unlink(missing_ok=True)
            return 0


if __name__ == "__main__":
    sys.exit(main())
