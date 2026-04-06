from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from models import Application, ApplicationStatus, Student, User, UserRole


def get_application_by_id(db: Session, application_id: int) -> Application | None:
    return db.get(Application, application_id)


def submit_application(db: Session, user: User) -> Application:
    if user.role != UserRole.APPLICANT:
        raise ValueError("invalid_role")

    existing = user.application
    if existing is None:
        app = Application(user_id=user.id, status=ApplicationStatus.PENDING)
        db.add(app)
        db.commit()
        db.refresh(app)
        return app

    if existing.status == ApplicationStatus.PENDING:
        raise ValueError("already_pending")
    if existing.status == ApplicationStatus.APPROVED:
        raise ValueError("already_approved")

    existing.status = ApplicationStatus.PENDING
    db.commit()
    db.refresh(existing)
    return existing


def approve_application(db: Session, application_id: int) -> Application | None:
    app = db.get(Application, application_id)
    if app is None:
        return None
    if app.status != ApplicationStatus.PENDING:
        raise ValueError("invalid_status")

    owner = db.get(User, app.user_id)
    if owner is None:
        return None

    owner.role = UserRole.STUDENT
    app.status = ApplicationStatus.APPROVED

    existing_student = db.scalars(
        select(Student).where(Student.user_id == owner.id)
    ).first()
    if existing_student is None:
        db.add(
            Student(
                user_id=owner.id,
                enrollment_date=datetime.now(UTC),
            )
        )

    db.commit()
    db.refresh(app)
    return app


def reject_application(db: Session, application_id: int) -> Application | None:
    app = db.get(Application, application_id)
    if app is None:
        return None
    if app.status != ApplicationStatus.PENDING:
        raise ValueError("invalid_status")

    app.status = ApplicationStatus.REJECTED
    db.commit()
    db.refresh(app)
    return app
