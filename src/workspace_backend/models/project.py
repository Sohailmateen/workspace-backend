from typing import TYPE_CHECKING

from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from workspace_backend.database.connection import Base

if TYPE_CHECKING:
    from workspace_backend.models.task import Task


class Project(Base):
    __tablename__ = "projects"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(100), nullable=False)

    tasks: Mapped[list["Task"]] = relationship(
        back_populates="project"
    )