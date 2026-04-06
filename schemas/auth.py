from pydantic import BaseModel, EmailStr, Field, field_validator


class RegisterRequest(BaseModel):
    email: EmailStr = Field(
        ...,
        max_length=255,
        description="Unique user email address.",
        examples=["applicant@example.com"],
    )
    password: str = Field(
        ...,
        min_length=8,
        max_length=72,
        description="User password (8 to 72 characters).",
        examples=["StrongPass123!"],
    )

    @field_validator("email")
    @classmethod
    def normalize_email(cls, v: str) -> str:
        return v.strip().lower()


class LoginRequest(BaseModel):
    email: EmailStr = Field(
        ...,
        max_length=255,
        description="Registered email address.",
        examples=["applicant@example.com"],
    )
    password: str = Field(
        ...,
        min_length=1,
        max_length=72,
        description="Account password.",
        examples=["StrongPass123!"],
    )

    @field_validator("email")
    @classmethod
    def normalize_email(cls, v: str) -> str:
        return v.strip().lower()


class TokenResponse(BaseModel):
    access_token: str = Field(
        ...,
        description="JWT access token to use in Authorization header.",
        examples=["eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."],
    )
    token_type: str = Field(
        default="bearer",
        description="Token type used by the API.",
        examples=["bearer"],
    )
