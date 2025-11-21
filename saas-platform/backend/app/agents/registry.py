"""
Agent registry for managing and executing different types of agents
"""
import logging
from typing import Dict, Any
from app.models.agent import Agent, AgentFramework

logger = logging.getLogger(__name__)


class AgentRegistry:
    """Registry for managing and executing agents"""

    def __init__(self):
        self.executors = {
            AgentFramework.CREWAI: self._execute_crewai,
            AgentFramework.AUTOGEN: self._execute_autogen,
            AgentFramework.AGNO: self._execute_agno,
            AgentFramework.LANGGRAPH: self._execute_langgraph,
            AgentFramework.CUSTOM: self._execute_custom,
        }

    def execute_agent(self, agent: Agent, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute an agent with the given input data

        Args:
            agent: Agent model instance
            input_data: Input data for the agent

        Returns:
            Dict containing execution results
        """
        logger.info(f"Executing agent {agent.name} with framework {agent.framework}")

        executor = self.executors.get(agent.framework)
        if not executor:
            raise ValueError(f"Unsupported agent framework: {agent.framework}")

        return executor(agent, input_data)

    def _execute_crewai(self, agent: Agent, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a CrewAI agent"""
        try:
            from app.agents.crewai_agent import execute_crewai_agent
            return execute_crewai_agent(agent, input_data)
        except ImportError:
            logger.warning("CrewAI not installed, using mock execution")
            return self._mock_execution(agent, input_data, "CrewAI")

    def _execute_autogen(self, agent: Agent, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Execute an AutoGen agent"""
        try:
            from app.agents.autogen_agent import execute_autogen_agent
            return execute_autogen_agent(agent, input_data)
        except ImportError:
            logger.warning("AutoGen not installed, using mock execution")
            return self._mock_execution(agent, input_data, "AutoGen")

    def _execute_agno(self, agent: Agent, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Execute an Agno agent"""
        try:
            from app.agents.agno_agent import execute_agno_agent
            return execute_agno_agent(agent, input_data)
        except ImportError:
            logger.warning("Agno not installed, using mock execution")
            return self._mock_execution(agent, input_data, "Agno")

    def _execute_langgraph(self, agent: Agent, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a LangGraph agent"""
        try:
            from app.agents.langgraph_agent import execute_langgraph_agent
            return execute_langgraph_agent(agent, input_data)
        except ImportError:
            logger.warning("LangGraph not installed, using mock execution")
            return self._mock_execution(agent, input_data, "LangGraph")

    def _execute_custom(self, agent: Agent, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Execute a custom agent"""
        from app.agents.custom_agent import execute_custom_agent
        return execute_custom_agent(agent, input_data)

    def _mock_execution(self, agent: Agent, input_data: Dict[str, Any], framework: str) -> Dict[str, Any]:
        """Mock execution for testing purposes"""
        return {
            "status": "success",
            "message": f"Mock execution of {framework} agent: {agent.name}",
            "input": input_data,
            "output": {
                "result": f"Successfully executed {agent.name} with {framework}",
                "framework": framework,
                "agent_id": str(agent.id)
            }
        }
