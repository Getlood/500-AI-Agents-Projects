"""
AutoGen agent executor
"""
import logging
from typing import Dict, Any
from app.models.agent import Agent

logger = logging.getLogger(__name__)


def execute_autogen_agent(agent: Agent, input_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    Execute an AutoGen agent

    Args:
        agent: Agent model instance
        input_data: Input data for the agent

    Returns:
        Dict containing execution results
    """
    logger.info(f"Executing AutoGen agent: {agent.name}")

    try:
        import autogen

        # Get configuration
        config = agent.config

        # Create config list for LLM
        config_list = config.get("llm_config", [
            {
                "model": "gpt-4",
                "api_key": "your-api-key"
            }
        ])

        # Create assistant agent
        assistant = autogen.AssistantAgent(
            name=agent.name,
            llm_config={
                "config_list": config_list,
                "temperature": config.get("temperature", 0.7)
            }
        )

        # Create user proxy
        user_proxy = autogen.UserProxyAgent(
            name="user_proxy",
            human_input_mode="NEVER",
            max_consecutive_auto_reply=config.get("max_replies", 10),
            code_execution_config={"work_dir": "coding"}
        )

        # Get message from input
        message = input_data.get("message", "Hello!")

        # Initiate chat
        user_proxy.initiate_chat(assistant, message=message)

        # Get last message
        last_message = user_proxy.last_message()

        return {
            "status": "success",
            "input": input_data,
            "output": {
                "result": last_message.get("content", ""),
                "framework": "AutoGen"
            }
        }

    except Exception as e:
        logger.error(f"Error executing AutoGen agent: {e}")
        return {
            "status": "error",
            "error": str(e),
            "input": input_data
        }
