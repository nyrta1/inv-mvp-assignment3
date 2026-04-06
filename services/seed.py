import logging

from sqlalchemy import select
from sqlalchemy.orm import Session

from core.security import hash_password
from models import Student, User, UserRole

logger = logging.getLogger(__name__)

SEED_USERS: list[tuple[str, str, UserRole]] = [
    ("admin@test.com", "admin", UserRole.ADMIN),
    ("teacher@test.com", "teacher", UserRole.TEACHER),
    ("student@test.com", "student", UserRole.STUDENT),
]


def run_seed(db: Session) -> None:
    for email, password, role in SEED_USERS:
        exists = db.scalars(select(User).where(User.email == email)).first()
        if exists:
            continue
        user = User(
            email=email,
            password_hash=hash_password(password),
            role=role,
        )
        db.add(user)
        db.commit()
        db.refresh(user)
        logger.info("Seeded user id=%s role=%s", user.id, role.value)

        if role == UserRole.STUDENT:
            has_student = db.scalars(
                select(Student).where(Student.user_id == user.id)
            ).first()
            if has_student is None:
                db.add(Student(user_id=user.id))
                db.commit()
