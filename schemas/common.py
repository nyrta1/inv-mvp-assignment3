from pydantic import BaseModel, Field


class ErrorResponse(BaseModel):
    detail: str | list[dict[str, object]] = Field(
        ...,
        description="Error details. String for simple errors, list for validation errors.",
        examples=[
            "Could not validate credentials",
            "Insufficient permissions",
            [{"loc": ["body", "email"], "msg": "value is not a valid email address"}],
        ],
    )
