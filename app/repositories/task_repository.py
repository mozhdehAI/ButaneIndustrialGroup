"""Database repository layer for tasks."""
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete
from typing import Optional, List
from app.models import Task


class TaskRepository:
    """Repository for task database operations."""
    
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def create(self, task_data: dict) -> Task:
        """Create a new task."""
        task = Task(**task_data)
        self.db.add(task)
        await self.db.commit()
        await self.db.refresh(task)
        return task
    
    async def get_by_id(self, task_id: int) -> Optional[Task]:
        """Get a task by ID."""
        result = await self.db.execute(select(Task).where(Task.id == task_id))
        return result.scalar_one_or_none()
    
    async def get_all(self, status: Optional[str] = None) -> List[Task]:
        """Get all tasks, optionally filtered by status."""
        query = select(Task)
        if status:
            query = query.where(Task.status == status)
        query = query.order_by(Task.created_at.desc())
        result = await self.db.execute(query)
        return list(result.scalars().all())
    
    async def update(self, task_id: int, task_data: dict) -> Optional[Task]:
        """Update a task."""
        task = await self.get_by_id(task_id)
        if not task:
            return None
        
        for key, value in task_data.items():
            if value is not None:
                setattr(task, key, value)
        
        await self.db.commit()
        await self.db.refresh(task)
        return task
    
    async def delete(self, task_id: int) -> bool:
        """Delete a task."""
        task = await self.get_by_id(task_id)
        if not task:
            return False
        
        await self.db.execute(delete(Task).where(Task.id == task_id))
        await self.db.commit()
        return True

