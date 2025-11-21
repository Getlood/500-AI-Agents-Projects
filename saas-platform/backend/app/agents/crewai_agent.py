"""
CrewAI agent executor
"""
import logging
from typing import Dict, Any
from app.models.agent import Agent

logger = logging.getLogger(__name__)


def execute_crewai_agent(agent: Agent, input_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Execute a CrewAI agent

    Args:
        agent: Agent model instance
        input_data: Input data for the agent

    Returns:
        Dict containing execution results
    """
    logger.info(f"Executing CrewAI agent: {agent.name}")

    try:
        from crewai import Agent as CrewAIAgent, Task, Crew

        # Get configuration
        config = agent.config

        # Create CrewAI agent
        crew_agent = CrewAIAgent(
            role=config.get("role", "Assistant"),
            goal=config.get("goal", "Complete the task"),
            backstory=config.get("backstory", "You are a helpful AI agent"),
            verbose=True,
            allow_delegation=config.get("allow_delegation", False)
        )

        # Create task
        task_description = input_data.get("task", "Complete the given task")
        task = Task(
            description=task_description,
            agent=crew_agent,
            expected_output=input_data.get("expected_output", "Task completion confirmation")
        )

        # Create and run crew
        crew = Crew(
            agents=[crew_agent],
            tasks=[task],
            verbose=True
        )

        result = crew.kickoff()

        return {
            "status": "success",
            "input": input_data,
            "output": {
                "result": str(result),
                "agent_role": config.get("role"),
                "framework": "CrewAI"
            }
        }

    except Exception as e:
        logger.error(f"Error executing CrewAI agent: {e}")
        return {
            "status": "error",
            "error": str(e),
            "input": input_data
        }
