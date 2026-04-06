from pydantic import BaseModel, ConfigDict, EmailStr, Field

from models.user import UserRole


class UserRead(BaseModel):
    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": 4,
                "email": "student@example.com",
                "role": "STUDENT",
            }
        },
    )

    id: int = Field(..., ge=1, description="User identifier.")
    email: EmailStr = Field(
        ...,
        max_length=255,
        description="User email address.",
        examples=["student@example.com"],
    )
    role: UserRole = Field(..., description="User role in the system.")
