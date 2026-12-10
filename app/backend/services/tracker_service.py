from datetime import date

from fastapi import HTTPException

from backend.core.auth import AuthContext
from backend.schemas.profile import (
    PeriodLogRequest,
    PhasePayload,
    TrackerStatusResponse,
)
from backend.services.profile_service import (
    activation_state,
    get_user_client,
    _parse_date,
)

from intelligent_cycle_tracker.period_logger.cycle_day_calculator import (
    calculate_cycle_position,
)
from intelligent_cycle_tracker.period_logger.phase_identifier import (
    identify_phase,
)

DEFAULT_BLEEDING_DURATION = 5


def get_tracker_status(auth: AuthContext) -> TrackerStatusResponse:
    client = get_user_client(auth)

    profile = (
        client.table("reproductive_profiles")
        .select(
            "usual_cycle_length, usual_bleeding_duration, last_period_start"
        )
        .eq("user_id", auth.user_id)
        .limit(1)
        .execute()
    )
    cycle_settings = (
        client.table("cycle_settings")
        .select("cycle_length, bleeding_duration")
        .eq("user_id", auth.user_id)
        .limit(1)
        .execute()
    )
    period_logs = (
        client.table("period_logs")
        .select("period_start, period_end")
        .eq("user_id", auth.user_id)
        .order("period_start", desc=True)
        .limit(1)
        .execute()
    )

    profile_row = profile.data[0] if profile.data else {}
    settings_row = cycle_settings.data[0] if cycle_settings.data else {}

    logged_start = (
        _parse_date(period_logs.data[0]["period_start"])
        if period_logs.data
        else None
    )
    profile_start = _parse_date(profile_row.get("last_period_start"))
    last_period_start = logged_start or profile_start

    cycle_length = (
        profile_row.get("usual_cycle_length")
        or settings_row.get("cycle_length")
    )
    bleeding_duration = (
        profile_row.get("usual_bleeding_duration")
        or settings_row.get("bleeding_duration")
        or DEFAULT_BLEEDING_DURATION
    )

    activation = activation_state(last_period_start, cycle_length)

    if activation.state != "active":
        return TrackerStatusResponse(
            state=activation.state,
            reasons=activation.reasons,
            cycle_length=cycle_length,
            bleeding_duration=bleeding_duration,
            last_period_start=last_period_start,
        )

    position = calculate_cycle_position(
        last_period_start=last_period_start,
        cycle_length=cycle_length,
        today=date.today(),
    )

    phase = None
    try:
        phase_result = identify_phase(
            cycle_day=position.cycle_day,
            cycle_length=cycle_length,
            bleeding_duration=min(bleeding_duration, cycle_length),
        )
        phase = PhasePayload(
            phase_name=phase_result.phase_name,
            phase_stage=phase_result.phase_stage,
            cycle_day=phase_result.cycle_day,
            phase_start_day=phase_result.phase_start_day,
            phase_end_day=phase_result.phase_end_day,
            days_remaining=phase_result.days_remaining,
            estimated_ovulation_day=phase_result.estimated_ovulation_day,
        )
    except (TypeError, ValueError):
        phase = None

    return TrackerStatusResponse(
        state="active",
        reasons=[],
        cycle_length=cycle_length,
        bleeding_duration=bleeding_duration,
        last_period_start=last_period_start,
        cycle_day=position.cycle_day,
        cycle_number=position.cycle_number,
        cycle_start=position.cycle_start,
        next_estimated_period=position.next_estimated_period,
        is_estimated=position.is_estimated,
        phase=phase,
    )


def log_period(auth: AuthContext, data: PeriodLogRequest) -> dict:
    if data.period_end and data.period_end < data.period_start:
        raise HTTPException(
            status_code=400,
            detail="period_end cannot be before period_start.",
        )

    if data.period_start > date.today():
        raise HTTPException(
            status_code=400,
            detail="Cannot log a period in the future.",
        )

    client = get_user_client(auth)

    payload = {
        "user_id": auth.user_id,
        "period_start": data.period_start.isoformat(),
        "period_end": data.period_end.isoformat() if data.period_end else None,
    }

    existing = (
        client.table("period_logs")
        .select("id")
        .eq("user_id", auth.user_id)
        .eq("period_start", data.period_start.isoformat())
        .limit(1)
        .execute()
    )

    if existing.data:
        result = (
            client.table("period_logs")
            .update({"period_end": payload["period_end"]})
            .eq("id", existing.data[0]["id"])
            .execute()
        )
    else:
        result = client.table("period_logs").insert(payload).execute()

    if not result.data:
        raise HTTPException(status_code=400, detail="Could not log period.")

    return {
        "message": "Period logged.",
        "period_start": data.period_start.isoformat(),
        "period_end": (
            data.period_end.isoformat() if data.period_end else None
        ),
    }
