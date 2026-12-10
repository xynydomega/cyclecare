from datetime import date

from fastapi import HTTPException
from supabase import Client, ClientOptions, create_client

from backend.core.auth import AuthContext
from backend.core.config import settings
from backend.schemas.profile import (
    ActivationState,
    ContraceptiveCreate,
    ContraceptiveResponse,
    MedicationCreate,
    MedicationResponse,
    MedicationUpdate,
    ProfileResponse,
    ProfileUpdate,
)

PROFILE_COLUMNS = (
    "id, user_id, date_of_birth, menstrual_status, menarche_age, "
    "usual_cycle_length, usual_bleeding_duration, last_period_start, "
    "last_period_end, last_period_remembered, pregnancies, live_births, "
    "miscarriages, terminations, last_pregnancy_outcome_date, "
    "pregnant_or_postpartum, main_goal, other_goal, onboarding_completed"
)

PREGNANCY_FROM_MENSTRUAL = {
    "pregnant": "pregnant",
    "breastfeeding": "postpartum",
    "within_12_months_of_delivery": "postpartum",
}


def get_user_client(auth: AuthContext) -> Client:
    return create_client(
        settings.SUPABASE_URL,
        settings.SUPABASE_PUBLISHABLE_KEY,
        options=ClientOptions(
            headers={"Authorization": f"Bearer {auth.token}"}
        ),
    )


def calculate_age(date_of_birth: date | None) -> int | None:
    if not date_of_birth:
        return None
    today = date.today()
    age = today.year - date_of_birth.year
    if (today.month, today.day) < (date_of_birth.month, date_of_birth.day):
        age -= 1
    return age


def derive_pregnancy_status(
    current: str | None,
    menstrual_status: str | None,
) -> str | None:
    if current and current != "unknown":
        return current
    if menstrual_status:
        return PREGNANCY_FROM_MENSTRUAL.get(menstrual_status, "not_pregnant")
    return current or "unknown"


def activation_state(
    last_period_start: date | None,
    cycle_length: int | None,
) -> ActivationState:
    reasons: list[str] = []

    if last_period_start and cycle_length:
        return ActivationState(
            state="active",
            reasons=[],
            last_period_start=last_period_start,
            cycle_length=cycle_length,
        )

    if cycle_length:
        reasons.append("First day of last menstruation is missing.")
        return ActivationState(
            state="limited",
            reasons=reasons,
            cycle_length=cycle_length,
        )

    if last_period_start:
        reasons.append("Usual cycle length is missing.")
        return ActivationState(
            state="limited",
            reasons=reasons,
            last_period_start=last_period_start,
        )

    reasons.append("Cycle length and last period date are both missing.")
    return ActivationState(state="inactive", reasons=reasons)


def _age_for_needs_verification(
    status: str,
    end_date: date | None,
) -> bool:
    return (
        status == "using"
        and end_date is not None
        and end_date < date.today()
    )


def _medication_to_model(row: dict) -> MedicationResponse:
    return MedicationResponse(
        id=row["id"],
        name=row["name"],
        kind=row["kind"],
        components=row.get("components"),
        start_date=_parse_date(row.get("start_date")),
        end_date=_parse_date(row.get("end_date")),
        status=row["status"],
        verification=row["verification"],
        dosage_status=row.get("dosage_status"),
        needs_verification=_age_for_needs_verification(
            row["status"],
            _parse_date(row.get("end_date")),
        ),
    )


def _parse_date(value) -> date | None:
    if value is None:
        return None
    if isinstance(value, date):
        return value
    return date.fromisoformat(str(value)[:10])


def get_profile_response(auth: AuthContext) -> ProfileResponse:
    client = get_user_client(auth)

    profile = (
        client.table("reproductive_profiles")
        .select(PROFILE_COLUMNS)
        .eq("user_id", auth.user_id)
        .limit(1)
        .execute()
    )
    user_profile = (
        client.table("user_profiles")
        .select("username")
        .eq("user_id", auth.user_id)
        .limit(1)
        .execute()
    )
    settings_row = (
        client.table("cycle_settings")
        .select("cycle_length, bleeding_duration")
        .eq("user_id", auth.user_id)
        .limit(1)
        .execute()
    )
    meds = (
        client.table("profile_medications")
        .select("*")
        .eq("user_id", auth.user_id)
        .order("created_at")
        .execute()
    )
    contraceptives = (
        client.table("profile_contraceptives")
        .select("*")
        .eq("user_id", auth.user_id)
        .order("created_at")
        .execute()
    )

    profile_row = profile.data[0] if profile.data else {}
    username = user_profile.data[0].get("username") if user_profile.data else None
    cycle_settings = settings_row.data[0] if settings_row.data else {}

    last_period_start = _parse_date(profile_row.get("last_period_start"))
    usual_cycle = profile_row.get("usual_cycle_length")
    cycle_length = usual_cycle or cycle_settings.get("cycle_length")

    med_models = [_medication_to_model(r) for r in meds.data]
    contra_models = [
        ContraceptiveResponse(
            id=r["id"],
            method=r["method"],
            start_date=_parse_date(r.get("start_date")),
            last_used=_parse_date(r.get("last_used")),
            remember_dates=r.get("remember_dates", True),
        )
        for r in contraceptives.data
    ]

    return ProfileResponse(
        username=username,
        date_of_birth=_parse_date(profile_row.get("date_of_birth")),
        age=calculate_age(_parse_date(profile_row.get("date_of_birth"))),
        menstrual_status=profile_row.get("menstrual_status"),
        menarche_age=profile_row.get("menarche_age"),
        usual_cycle_length=profile_row.get("usual_cycle_length"),
        usual_bleeding_duration=profile_row.get("usual_bleeding_duration"),
        last_period_start=last_period_start,
        last_period_end=_parse_date(profile_row.get("last_period_end")),
        last_period_remembered=profile_row.get("last_period_remembered"),
        pregnant_or_postpartum=derive_pregnancy_status(
            profile_row.get("pregnant_or_postpartum"),
            profile_row.get("menstrual_status"),
        ),
        pregnancies=profile_row.get("pregnancies"),
        live_births=profile_row.get("live_births"),
        miscarriages=profile_row.get("miscarriages"),
        terminations=profile_row.get("terminations"),
        last_pregnancy_outcome_date=_parse_date(
            profile_row.get("last_pregnancy_outcome_date")
        ),
        main_goal=profile_row.get("main_goal"),
        other_goal=profile_row.get("other_goal"),
        onboarding_completed=bool(profile_row.get("onboarding_completed")),
        contraceptive_status="on" if contra_models else "off",
        contraceptives=contra_models,
        medications=med_models,
        activation=activation_state(last_period_start, cycle_length),
    )


def upsert_profile(
    auth: AuthContext,
    data: ProfileUpdate,
) -> ProfileResponse:
    client = get_user_client(auth)

    payload = data.model_dump(exclude_unset=True)
    if not payload:
        return get_profile_response(auth)

    existing = (
        client.table("reproductive_profiles")
        .select("id")
        .eq("user_id", auth.user_id)
        .limit(1)
        .execute()
    )

    if not existing.data:
        payload["user_id"] = auth.user_id
        client.table("reproductive_profiles").insert(payload).execute()
    else:
        payload["updated_at"] = date.today().isoformat()
        client.table("reproductive_profiles").update(payload).eq(
            "user_id", auth.user_id
        ).execute()

    return get_profile_response(auth)


def create_medication(
    auth: AuthContext,
    data: MedicationCreate,
) -> MedicationResponse:
    client = get_user_client(auth)
    payload = data.model_dump()
    payload["user_id"] = auth.user_id

    if payload["status"] == "discontinued" and payload["verification"] == "not_applicable":
        payload["verification"] = "not_verified"

    result = (
        client.table("profile_medications")
        .insert(payload)
        .execute()
    )
    if not result.data:
        raise HTTPException(status_code=400, detail="Could not add medication.")
    return _medication_to_model(result.data[0])


def update_medication(
    auth: AuthContext,
    medication_id: str,
    data: MedicationUpdate,
) -> MedicationResponse:
    client = get_user_client(auth)
    payload = data.model_dump(exclude_unset=True)

    if not payload:
        raise HTTPException(status_code=400, detail="No fields to update.")

    if payload.get("status") == "discontinued":
        verification = payload.get("verification")
        if verification is None:
            current = (
                client.table("profile_medications")
                .select("verification")
                .eq("id", medication_id)
                .eq("user_id", auth.user_id)
                .limit(1)
                .execute()
            )
            verification = current.data[0]["verification"] if current.data else "not_verified"
        if verification == "not_applicable":
            payload["verification"] = "not_verified"

    payload["updated_at"] = date.today().isoformat()

    result = (
        client.table("profile_medications")
        .update(payload)
        .eq("id", medication_id)
        .eq("user_id", auth.user_id)
        .execute()
    )
    if not result.data:
        raise HTTPException(status_code=404, detail="Medication not found.")
    return _medication_to_model(result.data[0])


def delete_medication(auth: AuthContext, medication_id: str) -> None:
    client = get_user_client(auth)
    result = (
        client.table("profile_medications")
        .delete()
        .eq("id", medication_id)
        .eq("user_id", auth.user_id)
        .execute()
    )
    if not result.data:
        raise HTTPException(status_code=404, detail="Medication not found.")


def create_contraceptive(
    auth: AuthContext,
    data: ContraceptiveCreate,
) -> ContraceptiveResponse:
    client = get_user_client(auth)
    payload = data.model_dump()
    payload["user_id"] = auth.user_id

    result = (
        client.table("profile_contraceptives")
        .insert(payload)
        .execute()
    )
    if not result.data:
        raise HTTPException(status_code=400, detail="Could not add contraceptive.")
    row = result.data[0]
    return ContraceptiveResponse(
        id=row["id"],
        method=row["method"],
        start_date=_parse_date(row.get("start_date")),
        last_used=_parse_date(row.get("last_used")),
        remember_dates=row.get("remember_dates", True),
    )


def delete_contraceptive(auth: AuthContext, contraceptive_id: str) -> None:
    client = get_user_client(auth)
    result = (
        client.table("profile_contraceptives")
        .delete()
        .eq("id", contraceptive_id)
        .eq("user_id", auth.user_id)
        .execute()
    )
    if not result.data:
        raise HTTPException(status_code=404, detail="Contraceptive not found.")
