import json
import logging
from agents.agent_config import AgentType
from communication.websocket_utils import send_streaming, send_reasoning, send_tool_use

logger = logging.getLogger()
logger.setLevel("INFO")

class WebSocketCallbackManager:
    """Manages callbacks for multiple agents to the same WebSocket connection"""
    
    def __init__(self):
        """Initialize the callback manager"""
        self.tool_use_tracking = set()  # Track (agent_name, toolUseId) combinations
        
    def create_callback_handler(self, agent_name):
        """
        Create a callback handler for the specified agent
        
        Returns a callback handler that sends data to the WebSocket.
        """
        def callback_handler(**kwargs):
            if "data" in kwargs:
                send_streaming(agent_name, kwargs["data"])
            elif "reasoningText" in kwargs:
                send_reasoning(agent_name, kwargs["reasoningText"])
            elif "current_tool_use" in kwargs:
                tool = kwargs["current_tool_use"]
                if tool.get("name"):
                    # Create a unique identifier for this agent+tool combination
                    tool_use_key = (agent_name, tool["toolUseId"])
                    
                    # Check if we've seen this combination before
                    if tool_use_key not in self.tool_use_tracking:
                        send_tool_use(
                            agent_name, 
                            tool["name"], 
                            tool.get("input", {})
                        )
                        self.tool_use_tracking.add(tool_use_key)
        
        return callback_handler
