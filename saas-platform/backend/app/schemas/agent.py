"""
Pydantic schemas for Agent API
"""
from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from uuid import UUID

from app.models.agent import AgentFramework, AgentCategory


class AgentBase(BaseModel):
    """Base agent schema"""
    name: str = Field(..., description="Agent name")
    description: str = Field(..., description="Agent description")
    framework: AgentFramework = Field(..., description="Agent framework")
    category: AgentCategory = Field(..., description="Agent category")
    config: Dict[str, Any] = Field(default_factory=dict, description="Agent configuration")
    input_schema: Dict[str, Any] = Field(default_factory=dict, description="JSON Schema for inputs")
    is_active: bool = Field(default=True, description="Is agent active")
    is_public: bool = Field(default=True, description="Is agent public")
    version: str = Field(default="1.0.0", description="Agent version")
    author: Optional[str] = Field(None, description="Agent author")
    tags: List[str] = Field(default_factory=list, description="Agent tags")


class AgentCreate(AgentBase):
    """Schema for creating an agent"""
    pass


class AgentUpdate(BaseModel):
    """Schema for updating an agent"""
    name: Optional[str] = None
    description: Optional[str] = None
    framework: Optional[AgentFramework] = None
    category: Optional[AgentCategory] = None
    config: Optional[Dict[str, Any]] = None
    input_schema: Optional[Dict[str, Any]] = None
    is_active: Optional[bool] = None
    is_public: Optional[bool] = None
    version: Optional[str] = None
    author: Optional[str] = None
    tags: Optional[List[str]] = None


class AgentResponse(AgentBase):
    """Schema for agent response"""
    id: UUID
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class AgentListResponse(BaseModel):
    """Schema for list of agents"""
    total: int
    agents: List[AgentResponse]
