from __future__ import annotations

from datetime import date
from decimal import ROUND_HALF_UP, Decimal

from scheme_common.dates import format_uk_date


def uk_date(value: date | None) -> str:
    return format_uk_date(value) if value else ""


def money(value: Decimal | None) -> str:
    if value is None:
        return ""
    # Round a half penny away from zero, not to the even penny.
    return f"{value.quantize(Decimal('0.01'), rounding=ROUND_HALF_UP):,.2f}"


def days(count: int) -> str:
    return "1 day" if count == 1 else f"{count} days"
