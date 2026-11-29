from fastapi import APIRouter, status
from pydantic import BaseModel, Field
from datetime import date

router = APIRouter()

class ProjectCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    description: str = Field(min_length=5, max_length=500)
    start_date: date = Field(default_factory=date.today)
    deadline: date

projects:list = []

@router.get("/")
def get_projects():
    return {"projects" : projects}

@router.post("/", status_code=status.HTTP_201_CREATED)
def create_project(project: ProjectCreate):
    projects.append(project)
    return {
        "message" : "project created",
        "project": project
    }