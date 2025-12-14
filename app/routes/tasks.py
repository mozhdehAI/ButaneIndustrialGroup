"""Task API routes."""
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional, List
from app.database import get_db
from app.services.task_service import TaskService
from app.schemas import TaskCreate, TaskUpdate, TaskResponse

router = APIRouter(prefix="/tasks", tags=["tasks"])


@router.get("", response_model=List[TaskResponse], status_code=status.HTTP_200_OK)
async def get_tasks(
    status: Optional[str] = Query(None, description="Filter tasks by status"),
    db: AsyncSession = Depends(get_db)
):
    """Get all tasks, optionally filtered by status."""
    service = TaskService(db)
    return await service.get_all_tasks(status)


@router.get("/{task_id}", response_model=TaskResponse, status_code=status.HTTP_200_OK)
async def get_task(
    task_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Get a task by ID."""
    service = TaskService(db)
    return await service.get_task_by_id(task_id)


@router.post("", response_model=TaskResponse, status_code=status.HTTP_201_CREATED)
async def create_task(
    task_data: TaskCreate,
    db: AsyncSession = Depends(get_db)
):
    """Create a new task."""
    service = TaskService(db)
    return await service.create_task(task_data)


@router.put("/{task_id}", response_model=TaskResponse, status_code=status.HTTP_200_OK)
async def update_task(
    task_id: int,
    task_data: TaskUpdate,
    db: AsyncSession = Depends(get_db)
):
    """Update a task (full update)."""
    service = TaskService(db)
    return await service.update_task(task_id, task_data)


@router.patch("/{task_id}", response_model=TaskResponse, status_code=status.HTTP_200_OK)
async def patch_task(
    task_id: int,
    task_data: TaskUpdate,
    db: AsyncSession = Depends(get_db)
):
    """Partially update a task."""
    service = TaskService(db)
    return await service.update_task(task_id, task_data)


@router.delete("/{task_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_task(
    task_id: int,
    db: AsyncSession = Depends(get_db)
):
    """Delete a task."""
    service = TaskService(db)
    await service.delete_task(task_id)
    return None

