from fastapi import HTTPException, status
from sqlalchemy.orm import Session

from workspace_backend.models.project import Project
from workspace_backend.models.user import User, UserRole


def get_project_for_user(
    db: Session,
    project_id: int,
    current_user: User,
) -> Project:
    project = db.get(Project, project_id)

    if project is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Project not found",
        )

    if (
        project.owner_id != current_user.id
        and current_user.role != UserRole.ADMIN
    ):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You don't have permission to access this project",
        )

    return project