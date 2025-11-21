"""
Agent database models
"""
from sqlalchemy import Column, String, Text, Boolean, DateTime, JSON, Enum as SQLEnum
from sqlalchemy.dialects.postgresql import UUID
from datetime import datetime
import uuid
import enum

from app.db.session import Base


class AgentFramework(str, enum.Enum):
    """Supported agent frameworks"""
    CREWAI = "crewai"
    AUTOGEN = "autogen"
    AGNO = "agno"
    LANGGRAPH = "langgraph"
    CUSTOM = "custom"


class AgentCategory(str, enum.Enum):
    """Agent categories by industry"""
    HEALTHCARE = "healthcare"
    FINANCE = "finance"
    EDUCATION = "education"
    CUSTOMER_SERVICE = "customer_service"
    RETAIL = "retail"
    TRANSPORTATION = "transportation"
    MANUFACTURING = "manufacturing"
    REAL_ESTATE = "real_estate"
    AGRICULTURE = "agriculture"
    ENERGY = "energy"
    ENTERTAINMENT = "entertainment"
    LEGAL = "legal"
    HR = "hr"
    HOSPITALITY = "hospitality"
    GAMING = "gaming"
    CYBERSECURITY = "cybersecurity"
    ECOMMERCE = "ecommerce"
    SUPPLY_CHAIN = "supply_chain"
    MEDIA = "media"
    GENERAL = "general"


class Agent(Base):
    """Agent model representing an AI agent"""

    __tablename__ = "agents"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String, unique=True, index=True, nullable=False)
    description = Column(Text, nullable=False)
    framework = Column(SQLEnum(AgentFramework), nullable=False)
    category = Column(SQLEnum(AgentCategory), nullable=False)

    # Configuration
    config = Column(JSON, default={})
    input_schema = Column(JSON, default={})  # JSON Schema for inputs

    # Status
    is_active = Column(Boolean, default=True)
    is_public = Column(Boolean, default=True)

    # Metadata
    version = Column(String, default="1.0.0")
    author = Column(String)
    tags = Column(JSON, default=[])

    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f"<Agent {self.name} ({self.framework})>"
