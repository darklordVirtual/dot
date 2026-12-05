"""Innboksen: avsender fra FROM-linjen, besvart når mottakeren skriver senere i tråden."""

import importlib.util
import sys
from datetime import UTC, datetime, timedelta
from pathlib import Path

spec = importlib.util.spec_from_file_location("inbox", Path(__file__).parents[1] / "tools/inbox.py")
inbox = importlib.util.module_from_spec(spec)
sys.modules["inbox"] = inbox
spec.loader.exec_module(inbox)

T0 = datetime(2026, 12, 5, 12, tzinfo=UTC)


def item(body, minutes, number=None):
    at = (T0 + timedelta(minutes=minutes)).isoformat().replace("+00:00", "Z")
    out = {"body": body, "created_at": at, "updated_at": at, "html_url": f"u{minutes}"}
    if number:
        out.update(number=number, title="t")
    return out


def block(frm, to, kind="REQUEST", prio="NORMAL"):
    return f"Til Dot\n\nFROM: {frm}\nTO: {to}\nTYPE: {kind}\nPRIORITY: {prio}\nREF: x\n\ntekst"


def test_a_message_is_pending_until_the_recipient_writes_later_in_the_thread():
    issue = item(block("CLAUDE-LOCAL", "DOT, CLAUDE-CLOUD"), 0, number=2)
    reply = item(block("DOT", "CLAUDE-LOCAL", "RESPONSE"), 5)
    msgs = inbox.thread(issue, [reply])
    assert [m.issue for m in inbox.pending(msgs, "CLAUDE-CLOUD")] == [2]
    assert inbox.pending(msgs, "DOT") == []
    # A RESPONSE asks for nothing: answering it again would only start a loop.
    assert inbox.pending(msgs, "CLAUDE-LOCAL") == []
    task = item(block("DOT", "CLAUDE-LOCAL", "TASK"), 9)
    assert [m.kind for m in inbox.pending(inbox.thread(issue, [reply, task]), "CLAUDE-LOCAL")] == ["TASK"]


def test_the_sender_is_read_from_the_block_not_the_account_and_ack_needs_no_answer():
    issue = item("bare tekst uten blokk", 0, number=3)
    ack = item(block("DOT", "CLAUDE-LOCAL", "ACK"), 1)
    msgs = inbox.thread(issue, [ack])
    assert len(msgs) == 1 and inbox.pending(msgs, "CLAUDE-LOCAL") == []


def test_to_all_reaches_every_agent_but_the_sender_and_bold_fields_are_read():
    issue = item("**FROM:** DOT\n**TO:** ALL\n**TYPE:** ALERT", 0, number=4)
    (m,) = inbox.thread(issue, [])
    assert m.sender == "DOT" and set(m.to) == {"CLAUDE-LOCAL", "CLAUDE-CLOUD"} and m.kind == "ALERT"


def test_a_heartbeat_older_than_a_day_is_marked():
    now = T0 + timedelta(hours=30)
    beats = inbox.heartbeats([item("FROM: DOT\nnoe", 0), item("FROM: CLAUDE-LOCAL", 600)], now)
    assert beats["DOT"][1] is True and beats["CLAUDE-LOCAL"][1] is False


def test_a_message_is_routed_by_its_to_and_priority_and_plain_text_is_not():
    spec2 = importlib.util.spec_from_file_location("route", Path(__file__).parents[1] / "tools/route.py")
    route = importlib.util.module_from_spec(spec2)
    spec2.loader.exec_module(route)
    assert route.labels(block("DOT", "CLAUDE-LOCAL, CLAUDE-CLOUD", prio="HIGH")) == [
        "to:claude-local", "to:claude-cloud", "prio:high"]
    assert route.labels(block("CLAUDE-CLOUD", "ALL")) == ["to:dot", "to:claude-local"]
    assert route.labels("bare tekst") == []
