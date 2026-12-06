from pydantic import BaseModel, EmailStr, Field, ConfigDict


class RegisterRequest(BaseModel):
    username: str = Field(
        min_length=3,
        max_length=30,
        pattern=r"^[a-zA-Z0-9_]+$"
    )

    email: EmailStr

    password: str = Field(
        min_length=8,
        max_length=128
    )

    model_config = ConfigDict(
        str_strip_whitespace=True
    )


class RegisterResponse(BaseModel):
    message: str
    user_id: str
    email: EmailStr
    username: str
