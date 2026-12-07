from datetime import date
from typing import TYPE_CHECKING
import uuid

from sqlalchemy import Date, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from workspace_backend.database.connection import Base

if TYPE_CHECKING:
    from workspace_backend.models.task import Task
    from workspace_backend.models.user import User


class Project(Base):
    __tablename__ = "projects"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[str] = mapped_column(String(500), nullable=False)
    start_date: Mapped[date] = mapped_column(Date, default=date.today, nullable=False)
    deadline: Mapped[date] = mapped_column(Date, nullable=False)

    tasks: Mapped[list["Task"]] = relationship(
        back_populates="project"
    )

    owner_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id"),
        nullable=False,
        index=True,
    )

    owner: Mapped["User"] = relationship()