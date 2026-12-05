"""Etikettene en melding skal ha: ``to:*`` fra TO og ``prio:*`` fra PRIORITY (PROTOCOL.md).

Leser meldingen fra miljøvariabelen ``BODY`` og skriver én etikett per linje. Ingen
etikett for tekst uten meldingsblokk. Etiketter legges bare til, aldri fjernes: det er
driverens jobb å flytte status.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from inbox import agents, header  # noqa: E402


def labels(body: str) -> list[str]:
    """Etikettene for *body*."""
    fields = header(body)
    if not fields:
        return []
    sender = agents(fields["FROM"])
    to = agents(fields["TO"])
    if "ALL" in to:
        to = tuple(a for a in ("DOT", "CLAUDE-LOCAL", "CLAUDE-CLOUD") if a not in sender)
    out = [f"to:{a.lower()}" for a in to]
    priority = fields.get("PRIORITY", "").split()[0].upper() if fields.get("PRIORITY") else ""
    if priority in ("HIGH", "CRITICAL"):
        out.append(f"prio:{priority.lower()}")
    return out


if __name__ == "__main__":
    print("\n".join(labels(os.environ.get("BODY", ""))))
