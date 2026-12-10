import urllib.parse

from fastapi import HTTPException
from supabase import Client
from supabase_auth.helpers import generate_pkce_challenge, generate_pkce_verifier

_pending_verifiers: dict[str, str] = {}


def create_google_auth_url(supabase_url: str, redirect_to: str) -> str:
    code_verifier = generate_pkce_verifier()
    code_challenge = generate_pkce_challenge(code_verifier)

    _pending_verifiers.clear()
    _pending_verifiers[redirect_to] = code_verifier

    query = urllib.parse.urlencode({
        "provider": "google",
        "redirect_to": redirect_to,
        "code_challenge": code_challenge,
        "code_challenge_method": "s256",
    })

    return f"{supabase_url}/auth/v1/authorize?{query}"


def complete_google_auth(
    supabase: Client,
    code: str,
    redirect_to: str
) -> dict:
    code_verifier = _pending_verifiers.pop(redirect_to, None)

    if code_verifier is None:
        raise HTTPException(
            status_code=400,
            detail="Sign-in session expired. Please try Google sign-in again."
        )

    try:
        response = supabase.auth.exchange_code_for_session({
            "auth_code": code,
            "code_verifier": code_verifier,
            "redirect_to": redirect_to,
        })
    except Exception:
        raise HTTPException(
            status_code=400,
            detail="Google sign-in failed. Please try again."
        )

    session = response.session

    if not session or not session.user:
        raise HTTPException(
            status_code=400,
            detail="Google sign-in failed. Please try again."
        )

    return {
        "message": "Signed in with Google successfully.",
        "access_token": session.access_token,
        "refresh_token": session.refresh_token,
        "user_id": str(session.user.id),
        "email": session.user.email,
    }
