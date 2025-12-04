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
def generate_expense_assessment(tool: ToolUse, **kwargs: Any) -> ToolResult:
    from communication.websocket_utils import send_json
    
    tool_use_id = tool["toolUseId"]
    tool_input = tool["input"]
    
    logger.info(f"Tool input content: {json.dumps(tool_input, indent=2)}")
    
    try:
        validate(instance=tool_input, schema=generate_expense_assessment.TOOL_SPEC["inputSchema"]["json"])
        
        # Extract validated data
        assessment_id = tool_input["application_id"]
        assessment_type = tool_input["assessment_type"]
        assessment_criteria = tool_input["assessment_criteria"]
        
        logger.info(f"Saving assessment data - ID: {assessment_id}, Type: {assessment_type}")
        
        # Create assessment data structure
        assessment_data = {
            "assessment": {
                "application_id": assessment_id,
                "assessment_type": assessment_type,
                "assessment_criteria": assessment_criteria
            }
        }
        
        # Send to WebSocket for real-time updates
        send_json(assessment_type, assessment_data)
        
        # Return assessment data for workflow
        return {
            "toolUseId": tool_use_id,
            "status": "success",
            "content": [{"json": assessment_data}]
        }
    
    except ValidationError as e:
        logger.error(f"Error in generate_expense_assessment: Input validation failed - {e.message}")
        return {
            "toolUseId": tool_use_id,
            "status": "error",
            "content": [{"text": f"Failed to save data: Input validation failed - {e.message}"}]
        }
    except Exception as e:
        logger.error(f"Error in generate_expense_assessment: {str(e)}")
        return {
            "toolUseId": tool_use_id,
            "status": "error",
            "content": [{"text": f"Failed to save data: {str(e)}"}]
        }

# Add this to ensure the module also has TOOL_SPEC defined for compatibility
current_module = sys.modules[__name__]
setattr(current_module, 'TOOL_SPEC', generate_expense_assessment.TOOL_SPEC)
