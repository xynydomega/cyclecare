from fastapi import HTTPException
from supabase import Client
from supabase_auth.errors import AuthApiError

from backend.schemas.auth import RegisterRequest


def register_user(
    supabase: Client,
    user_data: RegisterRequest
):
    """
    Register a new CycleCare user through Supabase Auth.

    Supabase handles password storage and authentication.
    The database trigger handles profile initialization.
    """

    try:
        response = supabase.auth.sign_up({
            "email": user_data.email,
            "password": user_data.password,
            "options": {
                "data": {
                    "username": user_data.username
                }
            }
        })

        if not response.user:
            raise HTTPException(
                status_code=400,
                detail="Registration could not be completed."
            )

        session = response.session
        return {
            "message": (
                "Registration successful."
                if session
                else "Registration successful. Check your email to confirm your account."
            ),
            "user_id": str(response.user.id),
            "email": response.user.email,
            "username": user_data.username,
            "email_confirmation_required": session is None,
            "access_token": session.access_token if session else None,
            "refresh_token": session.refresh_token if session else None,
        }

    except HTTPException:
        raise

    except AuthApiError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error) or "Registration failed. Please check your details and try again."
        )

    except Exception:
        raise HTTPException(
            status_code=400,
            detail="Registration failed. Please check your details and try again."
        )


def login_user(
    supabase: Client,
    email: str,
    password: str,
):
    try:
        response = supabase.auth.sign_in_with_password({
            "email": email,
            "password": password,
        })
    except AuthApiError as error:
        raise HTTPException(
            status_code=401,
            detail=str(error) or "Invalid email or password.",
        )
    except Exception:
        raise HTTPException(
            status_code=401,
            detail="Invalid email or password.",
        )

    session = response.session
    if not session:
        raise HTTPException(
            status_code=401,
            detail="Could not sign in.",
        )

    return {
        "message": "Signed in successfully.",
        "user_id": str(response.user.id),
        "email": response.user.email,
        "access_token": session.access_token,
        "refresh_token": session.refresh_token,
    }
