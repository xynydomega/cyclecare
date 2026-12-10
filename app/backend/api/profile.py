from fastapi import APIRouter, Depends

from backend.core.auth import AuthContext, get_auth_context
from backend.schemas.profile import (
    ContraceptiveCreate,
    ContraceptiveResponse,
    MedicationCreate,
    MedicationResponse,
    MedicationUpdate,
    ProfileResponse,
    ProfileUpdate,
)
from backend.services import profile_service

router = APIRouter(prefix="/profile", tags=["Profile"])


@router.get("", response_model=ProfileResponse)
def read_profile(
    auth: AuthContext = Depends(get_auth_context),
):
    return profile_service.get_profile_response(auth)


@router.post("", response_model=ProfileResponse)
def create_or_update_profile(
    data: ProfileUpdate,
    auth: AuthContext = Depends(get_auth_context),
):
    return profile_service.upsert_profile(auth, data)


@router.patch("", response_model=ProfileResponse)
def patch_profile(
    data: ProfileUpdate,
    auth: AuthContext = Depends(get_auth_context),
):
    return profile_service.upsert_profile(auth, data)


@router.post(
    "/medications",
    response_model=MedicationResponse,
    status_code=201,
)
def add_medication(
    data: MedicationCreate,
    auth: AuthContext = Depends(get_auth_context),
):
    return profile_service.create_medication(auth, data)


@router.patch(
    "/medications/{medication_id}",
    response_model=MedicationResponse,
)
def edit_medication(
    medication_id: str,
    data: MedicationUpdate,
    auth: AuthContext = Depends(get_auth_context),
):
    return profile_service.update_medication(auth, medication_id, data)


@router.delete("/medications/{medication_id}", status_code=204)
def remove_medication(
    medication_id: str,
    auth: AuthContext = Depends(get_auth_context),
):
    profile_service.delete_medication(auth, medication_id)


@router.post(
    "/contraceptives",
    response_model=ContraceptiveResponse,
    status_code=201,
)
def add_contraceptive(
    data: ContraceptiveCreate,
    auth: AuthContext = Depends(get_auth_context),
):
    return profile_service.create_contraceptive(auth, data)


@router.delete("/contraceptives/{contraceptive_id}", status_code=204)
def remove_contraceptive(
    contraceptive_id: str,
    auth: AuthContext = Depends(get_auth_context),
):
    profile_service.delete_contraceptive(auth, contraceptive_id)
