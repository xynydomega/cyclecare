# CycleCare — Progress

## Project overview
CycleCare is a Python desktop app for tracking menstrual cycles. It calculates bleeding duration and estimates the next period from user input.

## Git history

| Commit | Date | Summary |
|--------|------|---------|
| `168e833` | 2026-11-06 | Initial CycleCare project setup (`.gitignore`, `requirements.txt`) |
| `5608abb` | 2026-11-09 | Build initial automatic cycle calculator and GUI |

## What’s done

### Project setup
- Repo initialized with `.gitignore` (venv, `__pycache__`, etc.)
- `requirements.txt` with `pytest` and `python-dotenv`
- Python virtual environment (`venv/`, Python 3.14)

### Cycle logic — `app/intelligent_cycle_tracker/automatic_cycle_tracker/cycle_calculator.py`
- `CycleRecord` dataclass (`first_day`, `last_day`, `bleeding_duration`, `cycle_length`)
- `calculate_bleeding_duration(first_day, last_day)` — inclusive day count; validates types and date order
- `create_cycle_record(first_day, last_day, cycle_length)` — validates cycle length and builds a record
- `estimate_next_period(first_day, cycle_length)` — **new, uncommitted** — adds `cycle_length` days to `first_day`

### GUI — `app/gui/cycle_gui.py`
- Tkinter window: “CycleCare - Cycle Calculator” (450×480)
- Fields: first day, last day, cycle length (spinbox, default 28, range 1–100)
- “Calculate” shows bleeding duration, cycle length, and estimated next period
- Error dialogs for invalid input

**Uncommitted GUI improvements:**
- Date pickers via `tkcalendar.DateEntry` (instead of free-text `YYYY-MM-DD` entries)
- Cycle-length input with validation
- Next-period estimate display
- Broader error handling (`ValueError`, `TypeError`, `tk.TclError`)
- Window resized to fit new controls

### Other
- Package `__init__.py` files for `app/gui` and `automatic_cycle_tracker`
- Empty placeholders: `app/main.py`, `period_logger.py` (not implemented)

## Current uncommitted changes
- Modified: `app/gui/cycle_gui.py`
- Modified: `app/intelligent_cycle_tracker/automatic_cycle_tracker/cycle_calculator.py`
- New (empty): `app/intelligent_cycle_tracker/automatic_cycle_tracker/period_logger.py`

## Not done yet
- [ ] Implement `period_logger.py` (persist period history)
- [ ] Implement `app/main.py` (app entry point)
- [ ] Tests for calculator/GUI
- [ ] Add `tkcalendar` to `requirements.txt` (used by GUI, not listed)
- [ ] Commit current working-tree changes
