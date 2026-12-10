from fastapi import APIRouter, Depends

from backend.core.auth import AuthContext, get_auth_context
from backend.schemas.profile import (
    PeriodLogRequest,
    TrackerStatusResponse,
)
from backend.services import tracker_service

router = APIRouter(prefix="/tracker", tags=["Tracker"])


@router.get("/status", response_model=TrackerStatusResponse)
def tracker_status(
    auth: AuthContext = Depends(get_auth_context),
):
    return tracker_service.get_tracker_status(auth)


@router.post("/log-period")
def log_period(
    data: PeriodLogRequest,
    auth: AuthContext = Depends(get_auth_context),
):
    return tracker_service.log_period(auth, data)
