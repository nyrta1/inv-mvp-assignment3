from pydantic import BaseModel, ConfigDict, Field, field_validator


class GradeCreate(BaseModel):
    student_id: int = Field(
        ...,
        ge=1,
        description="Student profile identifier receiving the grade.",
        examples=[1],
    )
    subject: str = Field(
        ...,
        min_length=1,
        max_length=100,
        description="Subject name.",
        examples=["Algorithms"],
    )
    grade: str = Field(
        ...,
        min_length=1,
        max_length=50,
        description="Grade value assigned by teacher.",
        examples=["A"],
    )

    @field_validator("subject", "grade")
    @classmethod
    def strip_not_empty(cls, v: str) -> str:
        s = v.strip()
        if not s:
            raise ValueError("Value cannot be empty")
        return s


class GradeRead(BaseModel):
    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": 10,
                "student_id": 1,
                "teacher_id": 2,
                "subject": "Algorithms",
                "grade": "A",
            }
        },
    )

    id: int = Field(..., ge=1, description="Grade identifier.")
    student_id: int = Field(..., ge=1, description="Student profile identifier.")
    teacher_id: int = Field(..., ge=1, description="Teacher user identifier.")
    subject: str = Field(..., description="Subject name.")
    grade: str = Field(..., description="Assigned grade.")
