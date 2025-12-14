"""Service layer for task business logic."""
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional, List
from app.repositories.task_repository import TaskRepository
from app.schemas import TaskCreate, TaskUpdate, TaskResponse, TaskStatus
from fastapi import HTTPException, status


class TaskService:
    """Service for task business logic."""
    
    def __init__(self, db: AsyncSession):
        self.repository = TaskRepository(db)
    
    async def create_task(self, task_data: TaskCreate) -> TaskResponse:
        """Create a new task."""
        try:
            task_dict = task_data.model_dump()
            task = await self.repository.create(task_dict)
            return TaskResponse.model_validate(task)
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to create task: {str(e)}"
            )
    
    async def get_task_by_id(self, task_id: int) -> TaskResponse:
        """Get a task by ID."""
        task = await self.repository.get_by_id(task_id)
        if not task:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Task with id {task_id} not found"
            )
        return TaskResponse.model_validate(task)
    
    async def get_all_tasks(self, status_filter: Optional[str] = None) -> List[TaskResponse]:
        """Get all tasks, optionally filtered by status."""
        try:
            # Validate status if provided
            if status_filter:
                try:
                    TaskStatus(status_filter)
                except ValueError:
                    raise HTTPException(
                        status_code=status.HTTP_400_BAD_REQUEST,
                        detail=f"Invalid status: {status_filter}. Valid values are: pending, in_progress, done, cancelled"
                    )
            
            tasks = await self.repository.get_all(status_filter)
            return [TaskResponse.model_validate(task) for task in tasks]
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to retrieve tasks: {str(e)}"
            )
    
    async def update_task(self, task_id: int, task_data: TaskUpdate) -> TaskResponse:
        """Update a task."""
        # Check if task exists
        await self.get_task_by_id(task_id)  # This will raise 404 if not found
        
        try:
            update_dict = task_data.model_dump(exclude_unset=True)
            if not update_dict:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="No fields to update"
                )
            
            task = await self.repository.update(task_id, update_dict)
            if not task:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"Task with id {task_id} not found"
                )
            return TaskResponse.model_validate(task)
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to update task: {str(e)}"
            )
    
    async def delete_task(self, task_id: int) -> None:
        """Delete a task."""
        # Check if task exists
        await self.get_task_by_id(task_id)  # This will raise 404 if not found
        
        try:
            success = await self.repository.delete(task_id)
            if not success:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail=f"Task with id {task_id} not found"
                )
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Failed to delete task: {str(e)}"
            )

