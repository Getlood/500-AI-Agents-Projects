"""
Pydantic schemas for Execution API
"""
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List
from datetime import datetime
from uuid import UUID

from app.models.execution import ExecutionStatus


class ExecutionCreate(BaseModel):
    """Schema for creating an execution"""
    agent_id: UUID = Field(..., description="Agent ID to execute")
    input_data: Dict[str, Any] = Field(default_factory=dict, description="Input data for agent")


class ExecutionResponse(BaseModel):
    """Schema for execution response"""
    id: UUID
    agent_id: UUID
    user_id: UUID
    status: ExecutionStatus
    input_data: Dict[str, Any]
    output_data: Dict[str, Any]
    error_message: Optional[str]
    task_id: Optional[str]
    started_at: Optional[datetime]
    completed_at: Optional[datetime]
    duration_seconds: Optional[int]
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ExecutionListResponse(BaseModel):
    """Schema for list of executions"""
    total: int
    executions: List[ExecutionResponse]
