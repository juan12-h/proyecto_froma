from pydantic import BaseModel, Field, ConfigDict
from datetime import date
from typing import Literal


class TasksBase(BaseModel):
    name: str = Field(..., min_length=4, max_length=50)
    description: str = Field(..., min_length=4, max_length=250)


class TasksCreate(TasksBase):
    expiration_date: date
    id_responsible: int = Field(..., gt=0)
    state: Literal["En progreso", "Finalizada", "Pendiente", "Eliminada"]


class TasksResponse(TasksBase):
    id: int
    expiration_date: date
    id_responsible: int
    state: Literal["En progreso", "Finalizada", "Pendiente", "Eliminada"]

    model_config = ConfigDict(from_attributes=True)