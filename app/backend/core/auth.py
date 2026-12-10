from dataclasses import dataclass

import jwt as pyjwt
from fastapi import Depends, Header, HTTPException
from jwt import PyJWKClient

from backend.core.config import settings

_jwks_client = PyJWKClient(settings.SUPABASE_JWKS_URL)


@dataclass
class AuthContext:
    user_id: str
    token: str


def get_auth_context(authorization: str = Header(default=None)) -> AuthContext:
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(
            status_code=401,
            detail="Not authenticated.",
        )

    token = authorization.split(" ", 1)[1]

    try:
        signing_key = _jwks_client.get_signing_key_from_jwt(token)
        payload = pyjwt.decode(
            token,
            signing_key.key,
            algorithms=["ES256", "RS256"],
            audience="authenticated",
            options={"require": ["exp", "sub"]},
        )
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(
            status_code=401,
            detail="Invalid or expired token.",
        )

    user_id = payload.get("sub")
    if not user_id:
        raise HTTPException(
            status_code=401,
            detail="Invalid token.",
        )

    return AuthContext(user_id=user_id, token=token)


def get_current_user_id(
    auth: AuthContext = Depends(get_auth_context)
) -> str:
    return auth.user_id
