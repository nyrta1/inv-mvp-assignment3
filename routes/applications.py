import logging
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Path, status
from sqlalchemy.orm import Session

from core.deps import get_current_admin, get_current_applicant
from database.session import get_db
from models import User
from schemas.application import ApplicationRead
from schemas.common import ErrorResponse
from services import application_service

logger = logging.getLogger(__name__)

router = APIRouter(tags=["applications"])


@router.post(
    "",
    response_model=ApplicationRead,
    status_code=status.HTTP_201_CREATED,
    summary="Submit admission application",
    description="Creates an application for the authenticated APPLICANT.",
    responses={
        200: {"description": "OK"},
        201: {"description": "Application created"},
        400: {"model": ErrorResponse, "description": "Bad request"},
        401: {"model": ErrorResponse, "description": "Unauthorized"},
        403: {"model": ErrorResponse, "description": "Forbidden"},
        404: {"model": ErrorResponse, "description": "Not found"},
        409: {"model": ErrorResponse, "description": "Application already exists"},
        422: {"model": ErrorResponse, "description": "Validation error"},
    },
)
def create_application(
    db: Annotated[Session, Depends(get_db)],
    current_user: Annotated[User, Depends(get_current_applicant)],
) -> ApplicationRead:
    try:
        app = application_service.submit_application(db, current_user)
    except ValueError as exc:
        code = str(exc)
        if code == "invalid_role":
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions",
            ) from None
        if code in ("already_pending", "already_approved"):
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail="Application already exists",
            ) from None
        raise
    logger.info(
        "Application submitted application_id=%s user_id=%s",
        app.id,
        current_user.id,
    )
    return ApplicationRead.model_validate(app)


@router.post(
    "/{application_id}/approve",
    response_model=ApplicationRead,
    summary="Approve application",
    description="Approves a pending application. ADMIN role is required.",
    responses={
        200: {"description": "Application approved"},
        201: {"description": "Created"},
        400: {"model": ErrorResponse, "description": "Application cannot be approved"},
        401: {"model": ErrorResponse, "description": "Unauthorized"},
        403: {"model": ErrorResponse, "description": "Forbidden"},
        404: {"model": ErrorResponse, "description": "Application not found"},
        422: {"model": ErrorResponse, "description": "Validation error"},
    },
)
def approve_application(
    application_id: Annotated[
        int,
        Path(
            ge=1,
            description="Unique identifier of the application to approve.",
            examples=[1],
        ),
    ],
    db: Annotated[Session, Depends(get_db)],
    admin_user: Annotated[User, Depends(get_current_admin)],
) -> ApplicationRead:
    try:
        app = application_service.approve_application(db, application_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Application cannot be approved",
        ) from None
    if app is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Application not found",
        )
    logger.info(
        "Application approved application_id=%s admin_user_id=%s",
        app.id,
        admin_user.id,
    )
    return ApplicationRead.model_validate(app)


@router.post(
    "/{application_id}/reject",
    response_model=ApplicationRead,
    summary="Reject application",
    description="Rejects a pending application. ADMIN role is required.",
    responses={
        200: {"description": "Application rejected"},
        201: {"description": "Created"},
        400: {"model": ErrorResponse, "description": "Application cannot be rejected"},
        401: {"model": ErrorResponse, "description": "Unauthorized"},
        403: {"model": ErrorResponse, "description": "Forbidden"},
        404: {"model": ErrorResponse, "description": "Application not found"},
        422: {"model": ErrorResponse, "description": "Validation error"},
    },
)
def reject_application(
    application_id: Annotated[
        int,
        Path(
            ge=1,
            description="Unique identifier of the application to reject.",
            examples=[1],
        ),
    ],
    db: Annotated[Session, Depends(get_db)],
    admin_user: Annotated[User, Depends(get_current_admin)],
) -> ApplicationRead:
    try:
        app = application_service.reject_application(db, application_id)
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Application cannot be rejected",
        ) from None
    if app is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Application not found",
        )
    logger.info(
        "Application rejected application_id=%s admin_user_id=%s",
        app.id,
        admin_user.id,
    )
    return ApplicationRead.model_validate(app)
