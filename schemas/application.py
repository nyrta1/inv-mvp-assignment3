from pydantic import BaseModel, ConfigDict, Field

from models.application import ApplicationStatus


class ApplicationRead(BaseModel):
    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": 1,
                "user_id": 7,
                "status": "PENDING",
            }
        },
    )

    id: int = Field(..., ge=1, description="Application identifier.")
    user_id: int = Field(..., ge=1, description="Applicant user identifier.")
    status: ApplicationStatus = Field(..., description="Current application status.")
