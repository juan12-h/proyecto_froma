from fastapi import APIRouter, Depends, status
from sqlalchemy.ext.asyncio import AsyncSession

from core.database import get_db
from modules.tasks.tasks_schema import TasksCreate, TasksResponse
from modules.tasks.tasks_service import TasksService

router = APIRouter(prefix="/tasks", tags=["Tareas"])


@router.get("/", response_model=list[TasksResponse], status_code=status.HTTP_200_OK)
async def read_tasks(db: AsyncSession = Depends(get_db)):
    service = TasksService(db)
    return await service.get_all_tasks()


@router.post("/", response_model=TasksResponse, status_code=status.HTTP_201_CREATED)
async def create_tasks(tasks_in: TasksCreate, db: AsyncSession = Depends(get_db)):
    service = TasksService(db)
    return await service.create_tasks(tasks_in)