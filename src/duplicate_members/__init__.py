"""Duplicate member references in one member file."""

from __future__ import annotations

from collections import Counter
from collections.abc import Iterable

from generated import MemberRecord

__all__ = ["find_duplicates"]


def find_duplicates(rows: Iterable[MemberRecord]) -> list[tuple[str, int]]:
    """Each member reference on more than one row, with its count, in first row order."""
    counts = Counter(row.member_ref for row in rows)
    return [(member_ref, count) for member_ref, count in counts.items() if count > 1]
