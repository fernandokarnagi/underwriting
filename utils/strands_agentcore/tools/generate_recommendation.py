import logging
import json
import sys
from typing import Any
from jsonschema import validate, ValidationError
from strands.types.tools import ToolResult, ToolUse
from utils.toolspec_loader import load_toolspec_from_file

logger = logging.getLogger()
logger.setLevel("INFO")

@load_toolspec_from_file
def generate_recommendation(tool: ToolUse, **kwargs: Any) -> ToolResult:
    from communication.websocket_utils import send_json
    
    tool_use_id = tool["toolUseId"]
    tool_input = tool["input"]
    
    logger.info(f"Tool input content: {json.dumps(tool_input, indent=2)}")
    
    try:
        validate(instance=tool_input, schema=generate_recommendation.TOOL_SPEC["inputSchema"]["json"])
        
        # Extract validated data
        application_id = tool_input["application_id"]
        overall_recommendation = tool_input["overall_recommendation"]
        recommendation_rationale = tool_input["recommendation_rationale"]
        key_findings_summary = tool_input["key_findings_summary"]
        
        logger.info(f"Saving recommendation data - ID: {application_id}, Decision: {overall_recommendation}")
        
        # Create recommendation data structure
        recommendation_data = {
            "recommendation": {
                "application_id": application_id,
                "overall_recommendation": overall_recommendation,
                "recommendation_rationale": recommendation_rationale,
                "key_findings_summary": key_findings_summary
            }
        }
        
        # Send to WebSocket for real-time updates
        send_json("RECOMMENDATION", recommendation_data)
        
        # Return recommendation data for workflow
        return {
            "toolUseId": tool_use_id,
            "status": "success",
            "content": [{"json": recommendation_data}]
        }
    
    except ValidationError as e:
        logger.error(f"Error in generate_recommendation: Input validation failed - {e.message}")
        return {
            "toolUseId": tool_use_id,
            "status": "error",
            "content": [{"text": f"Failed to save data: Input validation failed - {e.message}"}]
        }
    except Exception as e:
        logger.error(f"Error in generate_recommendation: {str(e)}")
        return {
            "toolUseId": tool_use_id,
            "status": "error",
            "content": [{"text": f"Failed to save data: {str(e)}"}]
        }

# Add this to ensure the module also has TOOL_SPEC defined for compatibility
current_module = sys.modules[__name__]
setattr(current_module, 'TOOL_SPEC', generate_recommendation.TOOL_SPEC)
