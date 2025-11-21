"""
Execution database model for tracking agent runs
"""
from sqlalchemy import Column, String, Text, DateTime, JSON, Enum as SQLEnum, ForeignKey, Integer
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid
import enum

from app.db.session import Base


class ExecutionStatus(str, enum.Enum):
    """Execution status enumeration"""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"
    TIMEOUT = "timeout"


class Execution(Base):
    """Execution model for tracking agent execution"""

    __tablename__ = "executions"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)

    # Agent reference
    agent_id = Column(UUID(as_uuid=True), ForeignKey("agents.id"), nullable=False)

    # User reference
    user_id = Column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False)

    # Execution details
    status = Column(SQLEnum(ExecutionStatus), default=ExecutionStatus.PENDING, index=True)
    input_data = Column(JSON, default={})
    output_data = Column(JSON, default={})
    error_message = Column(Text)

    # Celery task ID for tracking
    task_id = Column(String, index=True)

    # Performance metrics
    started_at = Column(DateTime)
    completed_at = Column(DateTime)
    duration_seconds = Column(Integer)

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f"<Execution {self.id} - {self.status}>"
