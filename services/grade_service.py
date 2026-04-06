from sqlalchemy import select
from sqlalchemy.orm import Session

from models import Grade, Student, User, UserRole
from schemas.grade import GradeCreate


def create_grade(db: Session, teacher: User, data: GradeCreate) -> Grade | None:
    if teacher.role != UserRole.TEACHER:
        raise ValueError("invalid_role")

    student = db.get(Student, data.student_id)
    if student is None:
        return None

    grade = Grade(
        student_id=student.id,
        teacher_id=teacher.id,
        subject=data.subject,
        grade=data.grade,
    )
    db.add(grade)
    db.commit()
    db.refresh(grade)
    return grade


def list_grades_for_student_user(db: Session, user: User) -> list[Grade]:
    if user.role != UserRole.STUDENT:
        raise ValueError("invalid_role")

    student = db.scalars(select(Student).where(Student.user_id == user.id)).first()
    if student is None:
        return []

    stmt = select(Grade).where(Grade.student_id == student.id).order_by(Grade.id)
    return list(db.scalars(stmt).all())
