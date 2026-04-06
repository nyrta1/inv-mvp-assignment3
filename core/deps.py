from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from jose import JWTError

from core.security import decode_access_token
from database.session import get_db
from models import User, UserRole

security_scheme = HTTPBearer(
    auto_error=False,
    bearerFormat="JWT",
    description="Paste your token in the format: Bearer <JWT>",
)


def get_current_user(
    credentials: Annotated[
        HTTPAuthorizationCredentials | None, Depends(security_scheme)
    ],
    db: Annotated[Session, Depends(get_db)],
) -> User:
    if credentials is None or not credentials.credentials:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
        )
    try:
        payload = decode_access_token(credentials.credentials)
        sub = payload.get("sub")
        if sub is None:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Could not validate credentials",
            )
        user_id = int(sub)
    except JWTError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
        ) from None
    except (ValueError, TypeError):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
        ) from None

    user = db.get(User, user_id)
    if user is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Could not validate credentials",
        )
    return user


def require_roles(*allowed: UserRole):
    def checker(user: Annotated[User, Depends(get_current_user)]) -> User:
        if user.role not in allowed:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Insufficient permissions",
            )
        return user

    return checker


def _ensure_role(user: User, allowed: tuple[UserRole, ...]) -> User:
    if user.role not in allowed:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Insufficient permissions",
        )
    return user


def get_current_admin(user: Annotated[User, Depends(get_current_user)]) -> User:
    return _ensure_role(user, (UserRole.ADMIN,))


def get_current_applicant(user: Annotated[User, Depends(get_current_user)]) -> User:
    return _ensure_role(user, (UserRole.APPLICANT,))


def get_current_teacher(user: Annotated[User, Depends(get_current_user)]) -> User:
    return _ensure_role(user, (UserRole.TEACHER,))


def get_current_student(user: Annotated[User, Depends(get_current_user)]) -> User:
    return _ensure_role(user, (UserRole.STUDENT,))
