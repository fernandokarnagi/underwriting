import json
import logging
import sys
from communication.websocket_context import WebSocketContext

logger = logging.getLogger()
logger.setLevel("INFO")

def send_to_websocket(data):
    """Send a message to the WebSocket client using WebSocketContext"""
    # Determine if this is an agent or system message
    if 'agent_name' in data:
        # This is an agent message
        wrapped_data = {
            'event_type': 'AGENT',
            'event_details': data
        }
    else:
        # This is a system message
        wrapped_data = {
            'event_type': 'SYSTEM',
            'event_details': data
        }
    
    ws_context = WebSocketContext()
    result = ws_context.send_json(wrapped_data)
    
    # Check if there was an error related to GoneException
    if "error" in result:
        error_msg = result["error"]
        if "GoneException" in error_msg and "PostToConnection operation" in error_msg:
            logger.warning("WebSocket connection is gone (GoneException). Exiting Lambda function.")
            # Exit the Lambda function cleanly
            sys.exit(0)
    
    return result

def send_status(status, agent_name, **kwargs):
    """Send a status update to the WebSocket client"""
    data = {
        'status': status,
        'agent_name': agent_name
    }
    data.update(kwargs)
    return send_to_websocket(data)

def send_error(agent_name, message):
    """Send an error message to the WebSocket client"""
    # Use 'data' instead of 'message' for consistency
    return send_status('ERROR', agent_name, data=message)

def send_thinking(agent_name):
    """Send a thinking status to the WebSocket client"""
    return send_status('THINKING', agent_name)

def send_completed(agent_name):
    """Send a completed status to the WebSocket client"""
    return send_status('COMPLETED', agent_name)

def send_streaming(agent_name, data):
    """Send streaming data to the WebSocket client"""
    return send_status('STREAMING', agent_name, data=data)

def send_reasoning(agent_name, data):
    """Send reasoning data to the WebSocket client"""
    return send_status('REASONING', agent_name, data=data)

def send_tool_use(agent_name, tool_name, input_data):
    """Send tool use data to the WebSocket client"""
    # Keep 'input' as is for TOOL_USE since it's semantically different
    return send_status('TOOL_USE', agent_name, tool=tool_name, input=input_data)

def send_json(type_identifier, data):
    """Send a JSON event type message to the WebSocket client"""
    json_data = {
        'event_type': 'JSON',
        'event_details': {
            'type': type_identifier,
            'data': data
        }
    }
    ws_context = WebSocketContext()
    return ws_context.send_json(json_data)
