"""
Executions API endpoints
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import Optional
from uuid import UUID

from app.db.session import get_db
from app.models.execution import Execution, ExecutionStatus
from app.models.agent import Agent
from app.schemas.execution import ExecutionCreate, ExecutionResponse, ExecutionListResponse
from app.core.security import get_current_user
from app.tasks.agent_executor import execute_agent_task

router = APIRouter()


@router.post("", response_model=ExecutionResponse, status_code=status.HTTP_201_CREATED)
async def create_execution(
    execution_data: ExecutionCreate,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Create and start a new agent execution"""

    # Check if agent exists
    result = await db.execute(select(Agent).where(Agent.id == execution_data.agent_id))
    agent = result.scalar_one_or_none()

    if not agent:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Agent not found"
        )

    if not agent.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Agent is not active"
        )

    # Create execution record
    execution = Execution(
        agent_id=execution_data.agent_id,
        user_id=UUID(current_user["user_id"]),
        input_data=execution_data.input_data,
        status=ExecutionStatus.PENDING
    )

    db.add(execution)
    await db.commit()
    await db.refresh(execution)

    # Start async task
    task = execute_agent_task.delay(str(execution.id), str(agent.id), execution_data.input_data)
    execution.task_id = task.id
    await db.commit()
    await db.refresh(execution)

    return execution


@router.get("", response_model=ExecutionListResponse)
async def list_executions(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    status: Optional[ExecutionStatus] = None,
    agent_id: Optional[UUID] = None,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """List executions for the current user"""

    # Build query
    query = select(Execution).where(Execution.user_id == current_user["user_id"])

    if status:
        query = query.where(Execution.status == status)
    if agent_id:
        query = query.where(Execution.agent_id == agent_id)

    # Get total count
    count_query = select(func.count()).select_from(query.alias())
    total_result = await db.execute(count_query)
    total = total_result.scalar()

    # Get executions
    query = query.offset(skip).limit(limit).order_by(Execution.created_at.desc())
    result = await db.execute(query)
    executions = result.scalars().all()

    return {
        "total": total,
        "executions": executions
    }


@router.get("/{execution_id}", response_model=ExecutionResponse)
async def get_execution(
    execution_id: UUID,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Get a specific execution"""

    result = await db.execute(
        select(Execution).where(
            Execution.id == execution_id,
            Execution.user_id == current_user["user_id"]
        )
    )
    execution = result.scalar_one_or_none()

    if not execution:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Execution not found"
        )

    return execution


@router.delete("/{execution_id}", status_code=status.HTTP_204_NO_CONTENT)
async def cancel_execution(
    execution_id: UUID,
    current_user: dict = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """Cancel a running execution"""

    result = await db.execute(
        select(Execution).where(
            Execution.id == execution_id,
            Execution.user_id == current_user["user_id"]
        )
    )
    execution = result.scalar_one_or_none()

    if not execution:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Execution not found"
        )

    if execution.status not in [ExecutionStatus.PENDING, ExecutionStatus.RUNNING]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Execution is not running"
        )

    # Cancel task
    if execution.task_id:
        from app.tasks.celery_app import celery_app
        celery_app.control.revoke(execution.task_id, terminate=True)

    execution.status = ExecutionStatus.CANCELLED
    await db.commit()

    return None
