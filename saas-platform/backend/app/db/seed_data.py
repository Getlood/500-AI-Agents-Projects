"""
Seed data for initial agents
"""
import asyncio
import logging
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.db.session import AsyncSessionLocal
from app.models.agent import Agent, AgentFramework, AgentCategory
from app.models.user import User
from app.core.security import get_password_hash

logger = logging.getLogger(__name__)


SAMPLE_AGENTS = [
    {
        "name": "Medical Diagnosis Assistant",
        "description": "AI agent that helps analyze patient symptoms and provides preliminary diagnosis suggestions",
        "framework": AgentFramework.CREWAI,
        "category": AgentCategory.HEALTHCARE,
        "config": {
            "role": "Medical Diagnosis Assistant",
            "goal": "Analyze patient symptoms and provide accurate preliminary diagnosis",
            "backstory": "You are an experienced medical AI trained on extensive medical literature"
        },
        "input_schema": {
            "type": "object",
            "properties": {
                "symptoms": {"type": "string", "description": "Patient symptoms"},
                "age": {"type": "integer", "description": "Patient age"},
                "gender": {"type": "string", "description": "Patient gender"}
            },
            "required": ["symptoms"]
        },
        "tags": ["healthcare", "diagnosis", "medical"]
    },
    {
        "name": "Financial Advisor Bot",
        "description": "Provides personalized financial advice and investment recommendations",
        "framework": AgentFramework.AUTOGEN,
        "category": AgentCategory.FINANCE,
        "config": {
            "temperature": 0.7,
            "max_replies": 5
        },
        "input_schema": {
            "type": "object",
            "properties": {
                "income": {"type": "number", "description": "Monthly income"},
                "expenses": {"type": "number", "description": "Monthly expenses"},
                "goals": {"type": "string", "description": "Financial goals"}
            },
            "required": ["income", "expenses"]
        },
        "tags": ["finance", "investment", "advisory"]
    },
    {
        "name": "Customer Support Agent",
        "description": "Handles customer inquiries and provides product support",
        "framework": AgentFramework.CUSTOM,
        "category": AgentCategory.CUSTOMER_SERVICE,
        "config": {
            "type": "text_processor",
            "operation": "uppercase"
        },
        "input_schema": {
            "type": "object",
            "properties": {
                "text": {"type": "string", "description": "Customer message"},
                "category": {"type": "string", "description": "Support category"}
            },
            "required": ["text"]
        },
        "tags": ["customer-service", "support", "chatbot"]
    },
    {
        "name": "E-commerce Product Recommender",
        "description": "Analyzes user preferences and recommends products",
        "framework": AgentFramework.CUSTOM,
        "category": AgentCategory.ECOMMERCE,
        "config": {
            "type": "data_analyzer",
            "analysis_type": "count"
        },
        "input_schema": {
            "type": "object",
            "properties": {
                "user_history": {"type": "array", "description": "User purchase history"},
                "preferences": {"type": "object", "description": "User preferences"}
            },
            "required": ["user_history"]
        },
        "tags": ["ecommerce", "recommendation", "personalization"]
    },
    {
        "name": "Content Generator",
        "description": "Generates creative content for marketing and social media",
        "framework": AgentFramework.CREWAI,
        "category": AgentCategory.MEDIA,
        "config": {
            "role": "Content Creator",
            "goal": "Create engaging and creative content",
            "backstory": "You are a creative content writer with expertise in marketing"
        },
        "input_schema": {
            "type": "object",
            "properties": {
                "topic": {"type": "string", "description": "Content topic"},
                "tone": {"type": "string", "description": "Content tone (professional, casual, etc.)"},
                "length": {"type": "integer", "description": "Word count"}
            },
            "required": ["topic"]
        },
        "tags": ["content", "marketing", "copywriting"]
    },
    {
        "name": "Code Review Assistant",
        "description": "Reviews code and provides suggestions for improvement",
        "framework": AgentFramework.AUTOGEN,
        "category": AgentCategory.GENERAL,
        "config": {
            "temperature": 0.3,
            "max_replies": 3
        },
        "input_schema": {
            "type": "object",
            "properties": {
                "code": {"type": "string", "description": "Code to review"},
                "language": {"type": "string", "description": "Programming language"}
            },
            "required": ["code"]
        },
        "tags": ["development", "code-review", "programming"]
    },
    {
        "name": "HR Recruitment Screener",
        "description": "Screens job applications and ranks candidates",
        "framework": AgentFramework.CUSTOM,
        "category": AgentCategory.HR,
        "config": {
            "type": "data_analyzer",
            "analysis_type": "average"
        },
        "input_schema": {
            "type": "object",
            "properties": {
                "resume": {"type": "string", "description": "Candidate resume"},
                "job_requirements": {"type": "array", "description": "Job requirements"}
            },
            "required": ["resume", "job_requirements"]
        },
        "tags": ["hr", "recruitment", "screening"]
    },
    {
        "name": "Cybersecurity Threat Analyzer",
        "description": "Analyzes security logs and identifies potential threats",
        "framework": AgentFramework.CREWAI,
        "category": AgentCategory.CYBERSECURITY,
        "config": {
            "role": "Security Analyst",
            "goal": "Identify and analyze security threats",
            "backstory": "You are a cybersecurity expert with deep knowledge of threat patterns"
        },
        "input_schema": {
            "type": "object",
            "properties": {
                "logs": {"type": "array", "description": "Security logs"},
                "timeframe": {"type": "string", "description": "Analysis timeframe"}
            },
            "required": ["logs"]
        },
        "tags": ["cybersecurity", "security", "threat-detection"]
    }
]


async def create_default_user(db: AsyncSession) -> User:
    """Create a default user for testing"""

    # Check if user exists
    result = await db.execute(select(User).where(User.email == "demo@example.com"))
    user = result.scalar_one_or_none()

    if not user:
        user = User(
            email="demo@example.com",
            hashed_password=get_password_hash("demo123456"),
            full_name="Demo User",
            is_active=True
        )
        db.add(user)
        await db.commit()
        await db.refresh(user)
        logger.info("Created default user: demo@example.com")

    return user


async def seed_agents():
    """Seed the database with sample agents"""

    async with AsyncSessionLocal() as db:
        try:
            # Create default user
            await create_default_user(db)

            # Check existing agents
            result = await db.execute(select(Agent))
            existing_agents = result.scalars().all()

            if existing_agents:
                logger.info(f"Database already has {len(existing_agents)} agents")
                return

            # Create sample agents
            for agent_data in SAMPLE_AGENTS:
                agent = Agent(**agent_data)
                db.add(agent)
                logger.info(f"Created agent: {agent.name}")

            await db.commit()
            logger.info(f"Successfully seeded {len(SAMPLE_AGENTS)} agents")

        except Exception as e:
            logger.error(f"Error seeding data: {e}")
            await db.rollback()
            raise


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    asyncio.run(seed_agents())
