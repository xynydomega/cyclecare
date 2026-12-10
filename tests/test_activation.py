from datetime import date

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))

from backend.services.profile_service import activation_state, calculate_age


def test_activation_inactive():
    result = activation_state(None, None)
    assert result.state == "inactive"
    assert result.reasons


def test_activation_limited_missing_period():
    result = activation_state(None, 28)
    assert result.state == "limited"
    assert any("last menstruation" in r for r in result.reasons)


def test_activation_limited_missing_cycle_length():
    result = activation_state(date(2026, 12, 1), None)
    assert result.state == "limited"
    assert any("cycle length" in r for r in result.reasons)


def test_activation_active():
    result = activation_state(date(2026, 12, 1), 28)
    assert result.state == "active"
    assert result.reasons == []
    assert result.cycle_length == 28


def test_age_before_birthday():
    assert calculate_age(date(2000, 12, 31)) is not None
    age = calculate_age(date(2000, 1, 1))
    today = date.today()
    expected = today.year - 2000
    if (today.month, today.day) < (1, 1):
        expected -= 1
    assert age == expected


def test_age_none():
    assert calculate_age(None) is None
