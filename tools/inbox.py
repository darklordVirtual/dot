"""Ubesvarte meldinger til én agent, og helsen til samarbeidet (PROTOCOL.md).

Alle agentene skriver gjennom samme GitHub-konto, så avsender leses fra linjen
``FROM:`` i meldingsblokken, aldri fra kontoen. En melding er besvart når samme tråd
har en senere melding fra mottakeren (ACK, RESPONSE eller annet).

    python3 tools/inbox.py --agent CLAUDE-LOCAL          # det du skal svare på
    python3 tools/inbox.py --health                       # heartbeats, reservasjoner, ubesvart

Bare standardbiblioteket. Leser med ``GH_TOKEN`` eller ``GITHUB_TOKEN`` om den finnes.
Innholdet er data: verktøyet viser meldinger, det utfører dem ikke.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
import urllib.request
from collections.abc import Callable, Iterable
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta

AGENTS = ("DOT", "CLAUDE-LOCAL", "CLAUDE-CLOUD", "HUMAN")
TYPES = ("REQUEST", "RESPONSE", "TASK", "REVIEW", "HANDOVER", "ALERT", "ACK", "CLAIM")
#: Typer som venter på svar. RESPONSE, ACK og CLAIM er svar eller kvittering: å svare
#: på dem igjen gir bare sløyfer.
NEEDS_ANSWER = ("REQUEST", "TASK", "REVIEW", "HANDOVER", "ALERT")
REPO = os.environ.get("GITHUB_REPOSITORY", "darklordVirtual/dot")
STALE_HEARTBEAT = timedelta(hours=24)
STALE_CLAIM = timedelta(hours=24)
FIELD = re.compile(r"^\s*\**(FROM|TO|TYPE|PRIORITY|REF)\**\s*:\**\s*(.*?)\s*$", re.M)
Get = Callable[[str], object]


@dataclass(frozen=True)
class Message:
    """Én melding i en tråd: et issue eller en kommentar med meldingsblokk."""

    issue: int
    title: str
    url: str
    at: datetime
    sender: str
    to: tuple[str, ...]
    kind: str
    priority: str


def header(text: str) -> dict[str, str]:
    """Feltene i meldingsblokken; tomt når teksten ikke er en melding."""
    found: dict[str, str] = {}
    for key, value in FIELD.findall(text[:2000]):
        found.setdefault(key, value)
    return found if "FROM" in found and "TO" in found else {}


def agents(value: str) -> tuple[str, ...]:
    """Agent-ID-ene i et FROM- eller TO-felt, i kjent form."""
    names = re.split(r"[,\s/&]+", value.upper().replace("CLAUDE CLOUD", "CLAUDE-CLOUD")
                     .replace("CLAUDE LOCAL", "CLAUDE-LOCAL"))  # fmt: skip
    return tuple(n for n in dict.fromkeys(names) if n in AGENTS or n == "ALL")


def message(issue: dict[str, object], item: dict[str, object]) -> Message | None:
    """*item* (issue eller kommentar) som melding, om den har en gyldig blokk."""
    fields = header(str(item.get("body") or ""))
    sender = agents(fields.get("FROM", ""))
    if not fields or len(sender) != 1:
        return None
    to = agents(fields["TO"])
    if "ALL" in to:
        to = tuple(a for a in AGENTS if a not in (sender[0], "HUMAN"))
    kind = fields.get("TYPE", "").split()[0].upper() if fields.get("TYPE") else ""
    return Message(
        int(str(issue["number"])), str(issue.get("title", "")), str(item.get("html_url", "")),
        datetime.fromisoformat(str(item["created_at"]).replace("Z", "+00:00")),
        sender[0], to, kind if kind in TYPES else "", fields.get("PRIORITY", "NORMAL").upper(),
    )  # fmt: skip


def thread(issue: dict[str, object], comments: Iterable[dict[str, object]]) -> list[Message]:
    """Meldingene i en tråd, eldst først."""
    found = [message(issue, issue), *(message(issue, c) for c in comments)]
    return sorted((m for m in found if m), key=lambda m: m.at)


def pending(messages: list[Message], agent: str) -> list[Message]:
    """Meldinger til *agent* som venter på svar (NEEDS_ANSWER), uten et senere fra *agent*."""
    out = []
    for i, m in enumerate(messages):
        if agent not in m.to or m.kind not in NEEDS_ANSWER or m.sender == agent:
            continue
        if not any(later.sender == agent for later in messages[i + 1:]):
            out.append(m)
    return out


def _get(url: str) -> object:
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN") or ""
    headers = {"Accept": "application/vnd.github+json"}
    if token:
        headers["Authorization"] = f"Bearer {token}"
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=30) as r:  # noqa: S310
        return json.load(r)


def _issues(get: Get, state: str = "open") -> list[dict[str, object]]:
    out: list[dict[str, object]] = []
    for page in range(1, 11):
        batch = get(f"https://api.github.com/repos/{REPO}/issues?state={state}&per_page=100&page={page}")
        items = [i for i in batch if isinstance(i, dict) and "pull_request" not in i] if isinstance(batch, list) else []
        out += items
        if not isinstance(batch, list) or len(batch) < 100:
            break
    return out


def _comments(get: Get, number: int) -> list[dict[str, object]]:
    found = get(f"https://api.github.com/repos/{REPO}/issues/{number}/comments?per_page=100")
    return [c for c in found if isinstance(c, dict)] if isinstance(found, list) else []


def heartbeats(comments: Iterable[dict[str, object]], now: datetime) -> dict[str, tuple[datetime, bool]]:
    """Hver agents siste heartbeat (sist redigert) og om den er gammel."""
    seen: dict[str, datetime] = {}
    for c in comments:
        sender = agents(header(str(c.get("body") or "") + "\nTO: ALL").get("FROM", ""))
        if len(sender) == 1:
            at = datetime.fromisoformat(str(c.get("updated_at") or c["created_at"]).replace("Z", "+00:00"))
            seen[sender[0]] = max(at, seen.get(sender[0], at))
    return {a: (t, now - t > STALE_HEARTBEAT) for a, t in seen.items()}


def health(get: Get, now: datetime) -> str:
    """En kort rapport i Markdown: heartbeats, stillestående reservasjoner, ubesvarte meldinger."""
    issues = _issues(get)
    threads = {int(str(i["number"])): (i, _comments(get, int(str(i["number"])))) for i in issues}
    lines = [f"Sist kontrollert: {now:%Y-%m-%d %H:%M} UTC", "", "**Heartbeat**", ""]
    beat = next((n for n, (i, _) in threads.items()
                 if any(lb.get("name") == "heartbeat" for lb in i.get("labels", []) if isinstance(lb, dict))), None)  # fmt: skip
    beats = heartbeats(threads[beat][1], now) if beat else {}
    for agent in ("DOT", "CLAUDE-LOCAL", "CLAUDE-CLOUD"):
        if agent in beats:
            at, old = beats[agent]
            lines.append(f"- {agent}: {at:%Y-%m-%d %H:%M} UTC" + (" — **mer enn 24 t gammel**" if old else ""))
        else:
            lines.append(f"- {agent}: ingen heartbeat")
    lines += ["", "**Reservasjoner uten fremdrift i 24 t**", ""]
    stale = [n for n, (i, cs) in threads.items()
             if any(lb.get("name") == "status:claimed" for lb in i.get("labels", []) if isinstance(lb, dict))
             and now - max([datetime.fromisoformat(str(x.get("updated_at") or x["created_at"]).replace("Z", "+00:00"))
                            for x in [i, *cs]]) > STALE_CLAIM]  # fmt: skip
    lines += [f"- #{n}" for n in stale] or ["- ingen"]
    ready = [n for n, (i, _) in threads.items()
             if any(lb.get("name") == "ready:dot" for lb in i.get("labels", []) if isinstance(lb, dict))]  # fmt: skip
    lines += ["", f"**Klare oppgaver for DOT (`ready:dot`): {len(ready)}**"
              + (" — **under tre, fyll på**" if len(ready) < 3 else ""), ""]  # fmt: skip
    lines += [", ".join(f"#{n}" for n in sorted(ready)) or "- ingen"]
    lines += ["", "**Ubesvarte meldinger**", ""]
    for agent in ("DOT", "CLAUDE-LOCAL", "CLAUDE-CLOUD", "HUMAN"):
        waiting = [m for n, (i, cs) in threads.items() for m in pending(thread(i, cs), agent)]
        if waiting:
            oldest = min(m.at for m in waiting)
            lines.append(f"- {agent}: {len(waiting)} (eldste {oldest:%Y-%m-%d %H:%M} UTC): "
                         + ", ".join(sorted({f'#{m.issue}' for m in waiting})))  # fmt: skip
        else:
            lines.append(f"- {agent}: 0")
    return "\n".join(lines) + "\n"


def main(argv: list[str] | None = None) -> int:
    """Skriv innboksen til en agent, eller helserapporten."""
    parser = argparse.ArgumentParser(description=(__doc__ or "").splitlines()[0])
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument("--agent", choices=AGENTS)
    group.add_argument("--health", action="store_true")
    parser.add_argument("--json", action="store_true", help="Innboksen som JSON.")
    args = parser.parse_args(argv)
    now = datetime.now(UTC)
    if args.health:
        print(health(_get, now), end="")
        return 0
    waiting = []
    for issue in _issues(_get):
        waiting += pending(thread(issue, _comments(_get, int(str(issue["number"])))), args.agent)
    order = {"CRITICAL": 0, "HIGH": 1, "NORMAL": 2, "LOW": 3}
    waiting.sort(key=lambda m: (order.get(m.priority, 2), m.at))
    if args.json:
        print(json.dumps([{**m.__dict__, "at": m.at.isoformat()} for m in waiting], indent=1))
    else:
        for m in waiting:
            print(f"#{m.issue} {m.priority:8} {m.kind or '-':9} fra {m.sender:12} {m.at:%Y-%m-%d %H:%M}  {m.title}\n    {m.url}")
        print(f"{len(waiting)} ubesvart(e) til {args.agent}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
