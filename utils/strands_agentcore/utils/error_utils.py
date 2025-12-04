import logging
import traceback
from typing import Dict, Any, Optional
from communication.websocket_utils import send_error

logger = logging.getLogger()
logger.setLevel("INFO")

def handle_error(error: Exception, agent_name: str, log_prefix: str = "", return_response: bool = True) -> Optional[Dict[str, Any]]:
    """
    Handle an error by logging it and optionally sending it to the WebSocket
    
    Args:
        error: The exception that occurred
        agent_name: The name of the agent that encountered the error
        log_prefix: Optional prefix for the log message
        return_response: Whether to return a response object
        
    Returns:
        A response object if return_response is True, otherwise None
    """
    error_message = f"{log_prefix}: {str(error)}" if log_prefix else str(error)
    logger.error(error_message)
    logger.error(traceback.format_exc())
    
    # Send error to WebSocket
    send_error(agent_name, str(error))
    
    if return_response:
        return {
            'statusCode': 500,
            'body': f'Error: {str(error)}'
        }
    return None
