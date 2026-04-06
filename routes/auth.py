import logging

from typing import Annotated

from fastapi import APIRouter, Body, Depends, HTTPException, status
from sqlalchemy.orm import Session

from core.security import create_access_token
from database.session import get_db
from schemas.auth import LoginRequest, RegisterRequest, TokenResponse
from schemas.common import ErrorResponse
from schemas.user import UserRead
from services import auth_service

logger = logging.getLogger(__name__)

router = APIRouter(tags=["auth"])


@router.post(
    "/register",
    response_model=UserRead,
    status_code=status.HTTP_201_CREATED,
    summary="Register applicant user",
    description="Creates a new user account with role APPLICANT.",
    responses={
        201: {"description": "User successfully registered"},
        400: {"model": ErrorResponse, "description": "Bad request"},
        401: {"model": ErrorResponse, "description": "Unauthorized"},
        403: {"model": ErrorResponse, "description": "Forbidden"},
        404: {"model": ErrorResponse, "description": "Not found"},
        409: {"model": ErrorResponse, "description": "Email already exists"},
        422: {"model": ErrorResponse, "description": "Validation error"},
    },
)
def register(
    payload: Annotated[
        RegisterRequest,
        Body(
            examples=[
                {
                    "email": "applicant@example.com",
                    "password": "StrongPass123!",
                }
            ]
        ),
    ],
    db: Session = Depends(get_db),
) -> UserRead:
    if auth_service.get_user_by_email(db, payload.email):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Registration could not be completed",
        )
    user = auth_service.create_applicant(db, payload)
    logger.info("User registered user_id=%s", user.id)
    return UserRead.model_validate(user)


@router.post(
    "/login",
    response_model=TokenResponse,
    summary="Log in and get JWT",
    description=(
        "Authenticates user credentials and returns an access token. "
        "Use it in Swagger Authorize dialog as: Bearer <JWT>."
    ),
    responses={
        200: {"description": "Login successful"},
        400: {"model": ErrorResponse, "description": "Bad request"},
        401: {"model": ErrorResponse, "description": "Invalid credentials"},
        403: {"model": ErrorResponse, "description": "Forbidden"},
        404: {"model": ErrorResponse, "description": "Not found"},
        422: {"model": ErrorResponse, "description": "Validation error"},
    },
)
def login(
    payload: Annotated[
        LoginRequest,
        Body(
            examples=[
                {
                    "email": "applicant@example.com",
                    "password": "StrongPass123!",
                }
            ]
        ),
    ],
    db: Session = Depends(get_db),
) -> TokenResponse:
    user = auth_service.authenticate_user(db, payload.email, payload.password)
    if user is None:
        logger.info("Login failed")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )
    token = create_access_token(str(user.id))
    logger.info("Login successful user_id=%s", user.id)
    return TokenResponse(access_token=token)
