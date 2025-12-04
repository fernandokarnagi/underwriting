import os
import logging
from pathlib import Path
from typing import Dict, List, Optional, Callable

from strands import Agent
from strands.models import BedrockModel

from agents.agent_config import get_agent_config, AgentConfig, AgentType

# Import the entire tools module
import tools

logger = logging.getLogger()
logger.setLevel("INFO")

def load_prompt(prompt_file: str) -> Optional[str]:
    """Load prompt from a file"""
    prompts_dir = Path(__file__).parent.parent / "prompts"
    prompt_path = prompts_dir / prompt_file
    
    try:
        with open(prompt_path, "r", encoding="utf-8") as file:
            return file.read().strip()
    except Exception as e:
        logger.error(f"Warning: Could not read prompt file {prompt_file}: {e}")
        return None

class AgentFactory:
    """Factory for creating agents"""
    
    @staticmethod
    def get_bedrock_model():
        """Get the Bedrock model for agents"""

        # Get configuration from environment variables
        region_code = os.environ.get('REGION', 'us')
        model_type = os.environ.get('MODEL', 'Sonnet-4')
                
        # Map region code to target AWS region
        region_mapping = {
            'US': 'us-west-2',
            'APAC': 'ap-southeast-2',
            'EU': 'eu-central-1'
        }
        
        aws_region = region_mapping.get(region_code)

        model_id = "us.amazon.nova-lite-v1:0"
        
        logger.info(f"Mapped to AWS region: {aws_region}, using model ID: {model_id}")
        print("model_id: ", model_id)

        # Enable extending thinking ONLY for Claude models
        additional_request_fields = {}

        if "claude" in model_id.lower():
            additional_request_fields["thinking"] = {
                "type": "enabled",
                "budget_tokens": 1024
            }

        # Set token efficient tool use only on Sonnet-3.7
        if model_type == 'Sonnet-3.7':
            additional_request_fields["anthropic_beta"] = [ # Ignore this type error
                "token-efficient-tools-2025-02-19"
            ]

        logger.info(f"Additional_request_fields: {additional_request_fields}")

        _bedrock_model = BedrockModel(
            model_id=model_id,
            additional_request_fields=additional_request_fields
        )

        return _bedrock_model
    
    @classmethod
    def create_agent(
        cls, 
        agent_type: AgentType,
        callback_handler: Optional[Callable] = None
    ) -> Agent:
        """Create an agent of the specified type"""
        
        # Get configuration for this agent type
        config = get_agent_config(agent_type)
        
        # Load system prompt
        system_prompt = load_prompt(config.prompt_file)
        print("system_prompt: ", system_prompt)
        if not system_prompt:
            raise ValueError(f"Could not load prompt for agent: {config.name}")
        
        # Get tools for this agent type directly from the tools module
        tool_functions = []
        for tool_name in config.tools:
            if hasattr(tools, tool_name):
                tool_functions.append(getattr(tools, tool_name))
            else:
                logger.warning(f"Tool: '{tool_name}' configured for agent: '{config.name}' but not implemented")
        
        print("tool_functions: ", tool_functions)
        print("config.tools: ", config.tools)
        print("calling bedrock models")
        # Create and return the agent
        model = cls.get_bedrock_model()
        return Agent(
            model=model,
            system_prompt=system_prompt,
            load_tools_from_directory=False,
            tools=tool_functions,
            callback_handler=callback_handler
        )
