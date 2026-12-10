from pydantic import BaseModel, EmailStr, Field, ConfigDict


class RegisterRequest(BaseModel):
    username: str = Field(
        min_length=3,
        max_length=30,
        pattern=r"^[a-zA-Z0-9_]+$"
    )
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


class RegisterResponse(BaseModel):
    message: str
    user_id: str
    email: EmailStr
    username: str
    email_confirmation_required: bool
    access_token: str | None = None
    refresh_token: str | None = None


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=1, max_length=128)


class GoogleAuthUrlRequest(BaseModel):
    redirect_to: str = Field(min_length=10, max_length=500)


class GoogleAuthUrlResponse(BaseModel):
    url: str


class GoogleSessionRequest(BaseModel):
    code: str = Field(min_length=1)
    redirect_to: str = Field(min_length=10, max_length=500)


class SessionResponse(BaseModel):
    message: str
    access_token: str
    refresh_token: str
    user_id: str
    email: EmailStr
