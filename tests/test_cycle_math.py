from datetime import date, timedelta
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))

from intelligent_cycle_tracker.period_logger.cycle_day_calculator import (
    calculate_cycle_position,
)
from intelligent_cycle_tracker.period_logger.phase_identifier import (
    identify_phase,
)


def test_cycle_day_one():
    start = date(2026, 12, 1)
    pos = calculate_cycle_position(start, 28, today=start)
    assert pos.cycle_day == 1
    assert pos.cycle_number == 1
    assert pos.is_estimated is False


def test_cycle_day_rollover():
    start = date(2026, 12, 1)
    pos = calculate_cycle_position(start, 28, today=start + timedelta(days=30))
    assert pos.cycle_number == 2
    assert pos.cycle_day == 3
    assert pos.is_estimated is True


def test_next_period():
    start = date(2026, 12, 1)
    pos = calculate_cycle_position(start, 29, today=date(2026, 12, 10))
    assert pos.next_estimated_period == date(2026, 12, 30)


def test_phase_menstruation():
    phase = identify_phase(cycle_day=2, cycle_length=28, bleeding_duration=5)
    assert phase.phase_name == "Follicular Phase"
    assert phase.phase_stage == "Menstruating"


def test_phase_ovulation_window():
    phase = identify_phase(cycle_day=15, cycle_length=28, bleeding_duration=5)
    assert phase.phase_name == "Ovulatory Phase"
    assert phase.estimated_ovulation_day == 14


def test_phase_luteal():
    phase = identify_phase(cycle_day=24, cycle_length=28, bleeding_duration=5)
    assert phase.phase_name == "Luteal Phase"


def test_invalid_cycle_length():
    try:
        calculate_cycle_position(date(2026, 1, 1), 0, today=date(2026, 1, 2))
        raise AssertionError("expected ValueError")
    except ValueError:
        pass
