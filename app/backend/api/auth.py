from fastapi import APIRouter, Depends

from supabase import Client

from backend.core.config import settings
from backend.core.supabase import get_supabase_client
from backend.schemas.auth import (
    GoogleAuthUrlRequest,
    GoogleAuthUrlResponse,
    GoogleSessionRequest,
    LoginRequest,
    RegisterRequest,
    RegisterResponse,
    SessionResponse,
)
from backend.services.auth_service import login_user, register_user
from backend.services.oauth_service import (
    complete_google_auth,
    create_google_auth_url,
)


router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/register", response_model=RegisterResponse)
def register(
    user_data: RegisterRequest,
    supabase: Client = Depends(get_supabase_client)
):
    return register_user(supabase, user_data)


@router.post("/login")
def login(
    user_data: LoginRequest,
    supabase: Client = Depends(get_supabase_client)
):
    return login_user(supabase, user_data.email, user_data.password)


@router.post("/google/url", response_model=GoogleAuthUrlResponse)
def google_auth_url(user_data: GoogleAuthUrlRequest):
    url = create_google_auth_url(
        settings.SUPABASE_URL,
        user_data.redirect_to
    )
    return {"url": url}


@router.post("/google/session", response_model=SessionResponse)
def google_session(
    user_data: GoogleSessionRequest,
    supabase: Client = Depends(get_supabase_client)
):
    return complete_google_auth(
        supabase,
        user_data.code,
        user_data.redirect_to
    )
