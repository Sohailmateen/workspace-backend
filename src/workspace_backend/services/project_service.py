from sqlalchemy.orm import Session

from workspace_backend.models.project import Project
from workspace_backend.models.user import User, UserRole
from workspace_backend.repositories import project_repository
from workspace_backend.schemas.project import ProjectCreate, ProjectUpdate
from workspace_backend.services import authorization_service


def create_project(
    db: Session,
    data: ProjectCreate,
    current_user: User,
) -> Project:
    project_data = data.model_dump()
    project_data["owner_id"] = current_user.id

    return project_repository.create(db, project_data)


def list_projects(
    db: Session,
    current_user: User,
) -> list[Project]:
    if current_user.role == UserRole.ADMIN:
        return project_repository.get_all(db)

    return project_repository.get_by_owner(db, current_user.id)


def get_project(
    db: Session,
    project_id: int,
    current_user: User,
) -> Project:
    return authorization_service.get_project_for_user(
        db,
        project_id,
        current_user,
    )


def update_project(
    db: Session,
    project_id: int,
    data: ProjectUpdate,
    current_user: User,
) -> Project:
    project = authorization_service.get_project_for_user(
        db,
        project_id,
        current_user,
    )
    updates = data.model_dump(exclude_unset=True)

    return project_repository.update(db, project, updates)


def delete_project(
    db: Session,
    project_id: int,
    current_user: User,
) -> None:
    project = authorization_service.get_project_for_user(
        db,
        project_id,
        current_user,
    )
    project_repository.delete(db, project)