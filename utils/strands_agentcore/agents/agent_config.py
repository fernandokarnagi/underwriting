import json
from typing import Dict, List, Any, Optional
import logging
from enum import Enum, auto
from pathlib import Path

logger = logging.getLogger()
logger.setLevel("INFO")

# Load agent configuration from JSON
def load_agent_config():
    print("Loading agent config.............")
    config_path = Path(__file__).parent.parent / "config" / "agents.json"
    logger.info(f"Attempting to load agent configuration from {config_path}")
    
    try:
        with open(config_path, "r", encoding="utf-8") as f:
            config = json.load(f)
            logger.info(f"Successfully loaded configuration with {len(config.get('agents', []))} agents")
            print(f"Successfully loaded configuration with {len(config.get('agents', []))} agents")
            return config
    except Exception as e:
        logger.warning(f"Failed to load agent configuration: {str(e)}")
        raise

# Create AgentType dynamically from config
def create_agent_types():
    config = load_agent_config()
    
    # Create enum dict using auto() for values
    enum_dict = {}
    for agent in config["agents"]:
        enum_dict[agent["id"]] = auto()
    
    # Create the enum type
    AgentTypeEnum = Enum('AgentType', enum_dict)
    
    # Log each registered agent type
    for agent_type in AgentTypeEnum:
        logger.info(f"Registered agent type: {agent_type.name} with ID {agent_type.value}")
    
    return AgentTypeEnum

# Create AgentType enum dynamically
AgentType = create_agent_types()

class AgentConfig:
    """Configuration for an agent type"""
    
    def __init__(
        self,
        agent_type: AgentType,
        name: str,
        tools: List[str],
        prompt_file: Optional[str] = None,
    ):
        self.agent_type = agent_type
        self.name = name
        self.tools = tools
        self.prompt_file = prompt_file or f"{name}.txt"

# Build AGENT_CONFIGS from the JSON configuration
def build_agent_configs():
    config = load_agent_config()
    configs = {}
    
    for agent in config["agents"]:
        try:
            agent_type = getattr(AgentType, agent["id"])
            configs[agent_type] = AgentConfig(
                agent_type=agent_type,
                name=agent["name"],
                prompt_file=agent["prompt_file"],
                tools=agent["tools"]            )
            logger.info(f"Configured agent: {agent['name']} with prompt file {agent['prompt_file']}")
        except Exception as e:
            logger.error(f"Error configuring agent {agent['name']}: {str(e)}")
            # Re-raise the exception to fail fast
            raise
    
    return configs

# Define configurations for each agent type
AGENT_CONFIGS: Dict[AgentType, AgentConfig] = build_agent_configs()

def get_agent_config(agent_type: AgentType) -> AgentConfig:
    """Get configuration for an agent type"""
    if agent_type not in AGENT_CONFIGS:
        logger.error(f"No configuration found for agent type: {agent_type}")
        raise ValueError(f"No configuration found for agent type: {agent_type}")
    return AGENT_CONFIGS[agent_type]
