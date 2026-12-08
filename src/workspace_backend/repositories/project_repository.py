from uuid import UUID
from sqlalchemy import select
from sqlalchemy.orm import Session

from workspace_backend.models.project import Project


def create(db: Session, project_data: dict) -> Project:
    project = Project(**project_data)
    db.add(project)
    db.commit()
    db.refresh(project)
    return project


def get_all(db: Session) -> list[Project]:
    return list(db.scalars(select(Project)).all())


def get_by_owner(db: Session, owner_id: UUID) -> list[Project]:
    return list(
        db.scalars(select(Project).where(Project.owner_id == owner_id)).all()
    )


def get_by_id(db: Session, project_id: int) -> Project | None:
    return db.get(Project, project_id)


def update(db: Session, project: Project, updates: dict) -> Project:
    for field, value in updates.items():
        setattr(project, field, value)
    db.commit()
    db.refresh(project)
    return project


def delete(db: Session, project: Project) -> None:
    db.delete(project)
    db.commit()