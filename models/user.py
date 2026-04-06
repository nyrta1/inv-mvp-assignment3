import enum

from sqlalchemy import Enum, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from models.base import Base


class UserRole(str, enum.Enum):
    APPLICANT = "APPLICANT"
    STUDENT = "STUDENT"
    TEACHER = "TEACHER"
    ADMIN = "ADMIN"


class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    password_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    role: Mapped[UserRole] = mapped_column(
        Enum(UserRole, native_enum=False, length=20),
        nullable=False,
    )

    application: Mapped["Application | None"] = relationship(
        back_populates="user",
        uselist=False,
    )
    student_profile: Mapped["Student | None"] = relationship(
        back_populates="user",
        uselist=False,
    )


# Forward references for type checkers
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from models.application import Application
    from models.student import Student
