from datetime import date
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field, model_validator


class ProjectCreate(BaseModel):
    name: str = Field(min_length=2, max_length=100)
    description: str = Field(min_length=5, max_length=500)
    start_date: date = Field(default_factory=date.today)
    deadline: date

    @model_validator(mode="after")
    def validate_dates(self) -> "ProjectCreate":
        if self.deadline < self.start_date:
            raise ValueError("deadline cannot be earlier than start_date")
        return self


class ProjectUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=2, max_length=100)
    description: str | None = Field(default=None, min_length=5, max_length=500)
    start_date: date | None = None
    deadline: date | None = None

    @model_validator(mode="after")
    def validate_dates(self) -> "ProjectUpdate":
        if (
            self.start_date is not None
            and self.deadline is not None
            and self.deadline < self.start_date
        ):
            raise ValueError("deadline cannot be earlier than start_date")
        return self


class ProjectResponse(BaseModel):
    id: int
    name: str
    description: str
    start_date: date
    deadline: date
    owner_id: UUID

    model_config = ConfigDict(from_attributes=True)