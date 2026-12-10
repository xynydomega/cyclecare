from datetime import date
from typing import Literal, Optional

from pydantic import BaseModel, Field, field_validator

MenstrualStatus = Literal[
    "having_periods",
    "irregular_periods",
    "not_yet_started",
    "no_period_three_months",
    "pregnant",
    "breastfeeding",
    "within_12_months_of_delivery",
    "perimenopause",
    "after_menopause",
]

PregnancyStatus = Literal[
    "pregnant",
    "postpartum",
    "not_pregnant",
    "unknown",
]

MainGoal = Literal[
    "understand_symptoms",
    "manage_symptoms",
    "avoid_pregnancy",
    "conceive",
    "clinical_visits",
    "other",
]


class ProfileUpdate(BaseModel):
    date_of_birth: Optional[date] = None
    menstrual_status: Optional[MenstrualStatus] = None
    menarche_age: Optional[int] = Field(default=None, ge=5, le=40)
    usual_cycle_length: Optional[int] = Field(default=None, ge=1, le=100)
    usual_bleeding_duration: Optional[int] = Field(default=None, ge=1, le=100)
    last_period_start: Optional[date] = None
    last_period_end: Optional[date] = None
    last_period_remembered: Optional[bool] = None
    pregnancies: Optional[int] = Field(default=None, ge=0)
    live_births: Optional[int] = Field(default=None, ge=0)
    miscarriages: Optional[int] = Field(default=None, ge=0)
    terminations: Optional[int] = Field(default=None, ge=0)
    last_pregnancy_outcome_date: Optional[date] = None
    pregnant_or_postpartum: Optional[PregnancyStatus] = None
    main_goal: Optional[MainGoal] = None
    other_goal: Optional[str] = Field(default=None, max_length=500)
    onboarding_completed: Optional[bool] = None

    @field_validator("last_period_end")
    @classmethod
    def end_not_before_start(cls, value, info):
        return value


class ProfileCreate(ProfileUpdate):
    pass


class MedicationCreate(BaseModel):
    name: str = Field(min_length=1, max_length=200)
    kind: Literal["conventional", "herbal"] = "conventional"
    components: Optional[str] = Field(default=None, max_length=500)
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    status: Literal["using", "discontinued"] = "using"
    verification: Literal[
        "not_applicable", "not_verified", "verified"
    ] = "not_applicable"
    dosage_status: Optional[Literal["incomplete", "completed"]] = None


class MedicationUpdate(BaseModel):
    name: Optional[str] = Field(default=None, min_length=1, max_length=200)
    kind: Optional[Literal["conventional", "herbal"]] = None
    components: Optional[str] = Field(default=None, max_length=500)
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    status: Optional[Literal["using", "discontinued"]] = None
    verification: Optional[
        Literal["not_applicable", "not_verified", "verified"]
    ] = None
    dosage_status: Optional[Literal["incomplete", "completed"]] = None


class MedicationResponse(BaseModel):
    id: str
    name: str
    kind: str
    components: Optional[str] = None
    start_date: Optional[date] = None
    end_date: Optional[date] = None
    status: str
    verification: str
    dosage_status: Optional[str] = None
    needs_verification: bool = False


class ContraceptiveCreate(BaseModel):
    method: str = Field(min_length=1, max_length=100)
    start_date: Optional[date] = None
    last_used: Optional[date] = None
    remember_dates: bool = True


class ContraceptiveResponse(BaseModel):
    id: str
    method: str
    start_date: Optional[date] = None
    last_used: Optional[date] = None
    remember_dates: bool = True


class ActivationState(BaseModel):
    state: Literal["active", "limited", "inactive"]
    reasons: list[str] = []
    last_period_start: Optional[date] = None
    cycle_length: Optional[int] = None


class ProfileResponse(BaseModel):
    username: Optional[str] = None
    date_of_birth: Optional[date] = None
    age: Optional[int] = None
    menstrual_status: Optional[str] = None
    menarche_age: Optional[int] = None
    usual_cycle_length: Optional[int] = None
    usual_bleeding_duration: Optional[int] = None
    last_period_start: Optional[date] = None
    last_period_end: Optional[date] = None
    last_period_remembered: Optional[bool] = None
    pregnant_or_postpartum: Optional[str] = None
    pregnancies: Optional[int] = None
    live_births: Optional[int] = None
    miscarriages: Optional[int] = None
    terminations: Optional[int] = None
    last_pregnancy_outcome_date: Optional[date] = None
    main_goal: Optional[str] = None
    other_goal: Optional[str] = None
    onboarding_completed: bool = False
    contraceptive_status: Literal["on", "off"] = "off"
    contraceptives: list[ContraceptiveResponse] = []
    medications: list[MedicationResponse] = []
    activation: ActivationState


class PeriodLogRequest(BaseModel):
    period_start: date
    period_end: Optional[date] = None


class PhasePayload(BaseModel):
    phase_name: str
    phase_stage: str
    cycle_day: int
    phase_start_day: int
    phase_end_day: int
    days_remaining: int
    estimated_ovulation_day: int


class TrackerStatusResponse(BaseModel):
    state: Literal["active", "limited", "inactive"]
    reasons: list[str] = []
    cycle_length: Optional[int] = None
    bleeding_duration: Optional[int] = None
    last_period_start: Optional[date] = None
    cycle_day: Optional[int] = None
    cycle_number: Optional[int] = None
    cycle_start: Optional[date] = None
    next_estimated_period: Optional[date] = None
    is_estimated: Optional[bool] = None
    phase: Optional[PhasePayload] = None
