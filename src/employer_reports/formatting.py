from __future__ import annotations

from datetime import date
from decimal import ROUND_HALF_UP, Decimal

from scheme_common.dates import format_uk_date

_PENNY = Decimal("0.01")


def uk_date(value: date | None) -> str:
    return format_uk_date(value) if value else ""


def money(value: Decimal | None) -> str:
    if value is None:
        return ""
    return f"{value.quantize(_PENNY, rounding=ROUND_HALF_UP):,.2f}"


def days(count: int) -> str:
    return "1 day" if count == 1 else f"{count} days"
