"""
Custom agent executor
"""
import logging
from typing import Dict, Any
from app.models.agent import Agent

logger = logging.getLogger(__name__)


def execute_custom_agent(agent: Agent, input_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Execute a custom agent

    Args:
        agent: Agent model instance
        input_data: Input data for the agent

    Returns:
        Dict containing execution results
    """
    logger.info(f"Executing custom agent: {agent.name}")

    # Get custom execution logic from agent config
    config = agent.config

    # Example: Simple text processing agent
    if config.get("type") == "text_processor":
        text = input_data.get("text", "")
        operation = config.get("operation", "uppercase")

        if operation == "uppercase":
            result = text.upper()
        elif operation == "lowercase":
            result = text.lower()
        elif operation == "word_count":
            result = len(text.split())
        elif operation == "character_count":
            result = len(text)
        else:
            result = text

        return {
            "status": "success",
            "input": input_data,
            "output": {
                "result": result,
                "operation": operation
            }
        }

    # Example: Data analyzer agent
    elif config.get("type") == "data_analyzer":
        data = input_data.get("data", [])
        analysis_type = config.get("analysis_type", "count")

        if analysis_type == "count":
            result = len(data)
        elif analysis_type == "sum" and all(isinstance(x, (int, float)) for x in data):
            result = sum(data)
        elif analysis_type == "average" and all(isinstance(x, (int, float)) for x in data):
            result = sum(data) / len(data) if data else 0
        else:
            result = None

        return {
            "status": "success",
            "input": input_data,
            "output": {
                "result": result,
                "analysis_type": analysis_type,
                "data_size": len(data)
            }
        }

    # Default execution
    return {
        "status": "success",
        "message": f"Executed custom agent: {agent.name}",
        "input": input_data,
        "output": {
            "result": "Custom agent executed successfully",
            "agent_name": agent.name,
            "config": config
        }
    }
