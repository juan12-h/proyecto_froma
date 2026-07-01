from fastapi import HTTPException, status
from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession
from modules.tasks.tasks_schema import TasksCreate
from core.logger import logger


class TasksService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def get_all_tasks(self) -> list[dict]:
        logger.info("Consultando todas las tareas.")

        query = text("""
            SELECT id, name, description, expiration_date, id_responsible, state
            FROM tasks
            ORDER BY id ASC;
        """)

        result = await self.db.execute(query)
        return [dict(row) for row in result.mappings().all()]

    async def create_tasks(self, tasks_data: TasksCreate) -> dict:
        logger.info(f"Creando tarea {tasks_data.name}")

        # Validar duplicados
        dup = await self.db.execute(
            text("""
                SELECT id FROM tasks
                WHERE name = :name OR description = :description
            """),
            {"name": tasks_data.name, "description": tasks_data.description}
        )

        if dup.first():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="La tarea ya existe."
            )

        # Insertar tarea
        query = text("""
            INSERT INTO tasks (
                name,
                description,
                expiration_date,
                id_responsible,
                state
            )
            VALUES (
                :name,
                :description,
                :expiration_date,
                :id_responsible,
                :state
            )
            RETURNING id, name, description, expiration_date, id_responsible, state;
        """)

        try:
            result = await self.db.execute(query, {
                "name": tasks_data.name,
                "description": tasks_data.description,
                "expiration_date": tasks_data.expiration_date,
                "id_responsible": tasks_data.id_responsible,
                "state": tasks_data.state
            })

            await self.db.commit()
            return dict(result.mappings().first())

        except Exception as e:
            await self.db.rollback()
            logger.error(f"Error al guardar la tarea: {str(e)}")

            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Error al crear la tarea."
            )