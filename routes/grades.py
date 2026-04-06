import logging
from typing import Annotated

from fastapi import APIRouter, Body, Depends, HTTPException, status
from sqlalchemy.orm import Session

from core.deps import get_current_student, get_current_teacher
from database.session import get_db
from models import User
from schemas.common import ErrorResponse
from schemas.grade import GradeCreate, GradeRead
from services import grade_service

logger = logging.getLogger(__name__)

router = APIRouter(tags=["grades"])


@router.post(
    "",
    response_model=GradeRead,
    status_code=status.HTTP_201_CREATED,
    summary="Assign grade to student",
    description="Creates a grade record for a student. TEACHER role is required.",
    responses={
        200: {"description": "OK"},
        201: {"description": "Grade created"},
        400: {"model": ErrorResponse, "description": "Bad request"},
        401: {"model": ErrorResponse, "description": "Unauthorized"},
        403: {"model": ErrorResponse, "description": "Forbidden"},
        404: {"model": ErrorResponse, "description": "Student not found"},
        422: {"model": ErrorResponse, "description": "Validation error"},
    },
)
def create_grade(
    payload: Annotated[
        GradeCreate,
        Body(examples=[{"student_id": 1, "subject": "Algorithms", "grade": "A"}]),
    ],
    db: Annotated[Session, Depends(get_db)],
    teacher: Annotated[User, Depends(get_current_teacher)],
) -> GradeRead:
    try:
        grade = grade_service.create_grade(db, teacher, payload)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions",
        ) from None
    if grade is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Student not found",
        )
    logger.info(
        "Grade assigned grade_id=%s teacher_id=%s student_id=%s subject=%s",
        grade.id,
        teacher.id,
        grade.student_id,
        grade.subject,
    )
    return GradeRead.model_validate(grade)


@router.get(
    "/me",
    response_model=list[GradeRead],
    summary="List my grades",
    description="Returns grades for the authenticated STUDENT.",
    responses={
        200: {"description": "Grades returned"},
        201: {"description": "Created"},
        400: {"model": ErrorResponse, "description": "Bad request"},
        401: {"model": ErrorResponse, "description": "Unauthorized"},
        403: {"model": ErrorResponse, "description": "Forbidden"},
        404: {"model": ErrorResponse, "description": "Not found"},
        422: {"model": ErrorResponse, "description": "Validation error"},
    },
)
def list_my_grades(
    db: Annotated[Session, Depends(get_db)],
    student: Annotated[User, Depends(get_current_student)],
) -> list[GradeRead]:
    try:
        grades = grade_service.list_grades_for_student_user(db, student)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions",
        ) from None
    return [GradeRead.model_validate(g) for g in grades]
