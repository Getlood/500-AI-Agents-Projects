"""
Celery tasks for executing agents
"""
import logging
from datetime import datetime
from typing import Dict, Any
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import traceback

from app.tasks.celery_app import celery_app
from app.core.config import settings
from app.models.execution import ExecutionStatus
from app.agents.registry import AgentRegistry

logger = logging.getLogger(__name__)

# Create synchronous engine for Celery tasks
sync_engine = create_engine(
    settings.DATABASE_URL.replace("postgresql+asyncpg", "postgresql+psycopg2")
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=sync_engine)


@celery_app.task(bind=True, name="execute_agent_task")
def execute_agent_task(self, execution_id: str, agent_id: str, input_data: Dict[str, Any]):
    """
    Execute an agent asynchronously

    Args:
        execution_id: Execution record ID
        agent_id: Agent ID to execute
        input_data: Input data for the agent
    """
    db = SessionLocal()

    try:
        # Import models
        from app.models.execution import Execution
        from app.models.agent import Agent

        # Get execution record
        execution = db.query(Execution).filter(Execution.id == execution_id).first()
        if not execution:
            logger.error(f"Execution {execution_id} not found")
            return {"error": "Execution not found"}

        # Get agent
        agent = db.query(Agent).filter(Agent.id == agent_id).first()
        if not agent:
            execution.status = ExecutionStatus.FAILED
            execution.error_message = "Agent not found"
            db.commit()
            return {"error": "Agent not found"}

        # Update status to running
        execution.status = ExecutionStatus.RUNNING
        execution.started_at = datetime.utcnow()
        db.commit()

        logger.info(f"Starting execution {execution_id} for agent {agent.name}")

        # Execute agent
        registry = AgentRegistry()
        result = registry.execute_agent(agent, input_data)

        # Update execution with results
        execution.status = ExecutionStatus.COMPLETED
        execution.output_data = result
        execution.completed_at = datetime.utcnow()

        if execution.started_at:
            duration = (execution.completed_at - execution.started_at).total_seconds()
            execution.duration_seconds = int(duration)

        db.commit()

        logger.info(f"Execution {execution_id} completed successfully")
        return {"status": "completed", "result": result}

    except Exception as e:
        logger.error(f"Error executing agent: {e}", exc_info=True)

        try:
            execution.status = ExecutionStatus.FAILED
            execution.error_message = str(e)
            execution.completed_at = datetime.utcnow()

            if execution.started_at:
                duration = (execution.completed_at - execution.started_at).total_seconds()
                execution.duration_seconds = int(duration)

            db.commit()
        except Exception as db_error:
            logger.error(f"Error updating execution status: {db_error}")

        return {"error": str(e), "traceback": traceback.format_exc()}

    finally:
        db.close()
