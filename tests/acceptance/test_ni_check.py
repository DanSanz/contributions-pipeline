"""Acceptance tests: the NI number check, rule NI-01, the practice ticket.

Written by the team before the ticket starts. They fail until the ticket is done.
All data here is synthetic.
"""

import logging

import pytest
from ni_check import validate_file

from member_store import InMemoryMemberStore
from pipeline import settings
from pipeline.ingest_members import ingest_file
from tests.builders import make_member_record

# A row whose NI number is not in the standard form is held back with NI-01.


def test_wrong_form_is_held_back_with_ni_01():
    row = make_member_record(member_ref="M900001", ni_number="QQ12345A")
    result = validate_file([row], settings.AUDIT_ACTOR)
    assert result.accepted == []
    assert [(h.row, h.rule_id) for h in result.held_back] == [(row, "NI-01")]


@pytest.mark.parametrize(
    "raw",
    ["QQ1234567A", "qq123456A", "QQ123456E", "QQ123456", ""],
    ids=[
        "seven-digits",
        "small-letters",
        "last-letter-not-a-to-d",
        "no-last-letter",
        "empty",
    ],
)
def test_ni_number_not_in_the_standard_form_is_ni_01(raw):
    row = make_member_record(ni_number=raw)
    result = validate_file([row], settings.AUDIT_ACTOR)
    assert [h.rule_id for h in result.held_back] == ["NI-01"]


# A valid row carries on unchanged, and valid rows keep their order.


def test_valid_row_continues_unchanged():
    row = make_member_record(ni_number="QQ123456C")
    result = validate_file([row], settings.AUDIT_ACTOR)
    assert result.held_back == []
    assert result.accepted == [row]
    assert result.accepted[0] is row


def test_last_letter_d_is_valid():
    row = make_member_record(ni_number="QQ123456D")
    result = validate_file([row], settings.AUDIT_ACTOR)
    assert result.held_back == []


def test_valid_rows_continue_in_order_around_a_held_back_row():
    rows = [
        make_member_record(member_ref="M900001", ni_number="QQ110001A"),
        make_member_record(member_ref="M900002", ni_number="QQ12345A"),
        make_member_record(member_ref="M900003", ni_number="QQ110003B"),
    ]
    result = validate_file(rows, settings.AUDIT_ACTOR)
    assert [row.member_ref for row in result.accepted] == ["M900001", "M900003"]
    assert [h.row.member_ref for h in result.held_back] == ["M900002"]


# Each held back row is audited with the actor and the rule id. No personal data leaks.


def test_held_back_row_is_audited_with_actor_and_rule_id(audit_events):
    row = make_member_record(member_ref="M900001", ni_number="QQ12345A")
    validate_file([row], settings.AUDIT_ACTOR)
    [event] = audit_events.of_type("ni_held_back")
    assert event.subject_ref == "M900001"
    assert event.rule_id == "NI-01"
    assert event.actor == settings.AUDIT_ACTOR


def test_no_ni_number_or_dob_in_logs_or_audit(caplog, audit_events):
    row = make_member_record(
        member_ref="M900001", ni_number="QQ12345A", date_of_birth="14/03/1981"
    )
    with caplog.at_level(logging.DEBUG):
        validate_file([row], settings.AUDIT_ACTOR)
    events = audit_events.events
    recorded = caplog.text + " ".join(f"{e.subject_ref} {e.detail}" for e in events)
    assert "QQ12345A" not in recorded
    assert "14/03/1981" not in recorded


# Tracer: the nightly member load holds back the row and loads the rest.


def test_ingest_loads_valid_members_and_holds_back_ni_01(fixtures_dir, audit_events):
    store = InMemoryMemberStore()
    ingest_file(fixtures_dir / "members_E90011_20261207_ni.txt", store)
    assert [member.member_ref for member in store.all()] == ["M901101", "M901103"]
    held_back = audit_events.of_type("ni_held_back")
    assert [e.subject_ref for e in held_back] == ["M901102"]
