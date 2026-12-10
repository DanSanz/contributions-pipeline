from datetime import date
from decimal import Decimal

from employer_reports.formatting import days, money, uk_date


def test_money_has_two_places_and_separators():
    assert money(Decimal("12500")) == "12,500.00"


def test_money_rounds_a_half_penny_up():
    assert money(Decimal("0.125")) == "0.13"


def test_money_rounds_a_half_penny_up_with_separators():
    assert money(Decimal("1234.565")) == "1,234.57"


def test_money_rounds_a_negative_half_penny_away_from_zero():
    assert money(Decimal("-0.125")) == "-0.13"


def test_money_rounds_below_a_half_penny_down():
    assert money(Decimal("0.1249")) == "0.12"


def test_money_none_is_blank():
    assert money(None) == ""


def test_uk_date():
    assert uk_date(date(2026, 10, 22)) == "22/10/2026"


def test_days_singular():
    assert days(1) == "1 day"
    assert days(8) == "8 days"
