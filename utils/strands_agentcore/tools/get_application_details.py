import json
import logging
import os
from typing import Any
from strands.types.tools import ToolResult, ToolUse

logger = logging.getLogger()
logger.setLevel("INFO")

TOOL_SPEC = {
    "name": "get_application_details",
    "description": "Retrieves application details for a loan application",
    "inputSchema": {
        "json": {
            "type": "object",
            "properties": {
                "application_id": {
                    "type": "string",
                    "description": "The id of the loan application"
                }
            },
            "required": ["application_id"]
        }
    }
}

def get_application_details(tool: ToolUse, **kwargs: Any) -> ToolResult:
    tool_use_id = tool["toolUseId"]
    application_id = tool["input"]["application_id"]
    
    logger.info(f"Retrieving application details for application ID: {application_id}")

    # Get data bucket name from environment variable
    bucket_name = os.environ.get("BUCKET_NAME")
    #bucket_name = "loan-agent-data-471774948982-us-west-2"
    
    # For now, returning hardcoded application data regardless of application_id
    # In a production environment, this would fetch actual data based on the application_id
    application_data = {
        "application_id": "94c550eb-1d68-4438-9c8f-32f1123a9876",
        "applicant_details": {
            "name": "John Citizen",
            "age": 35,
            "address": {
                "street": "14 Darling Drive",
                "city": "Sydney",
                "state": "NSW",
                "postal_code": "2000"
            },
            "relationship_status": "SINGLE",
            "dependents": [],
            "number_of_adults": 1,
            "location_classification": "METRO"
        },
        "employment": {
            "employer_name": "Demo Company Pty Ltd",
            "position": "Manager",
            "annual_salary": "120000.00",
            "payment_frequency": "MONTHLY",
            "income_bracket": "COMFORTABLE"
        },
        "loan_details": {
            "amount": "460000.00",
            "purpose": "HOME_PURCHASE",
            "term": 30,
            "loan_type": "REFINANCE",
            "interest_rate": {
                "type": "VARIABLE",
                "rate": "6.0"
            }
        },
        "documents": [
            {
                "document_type": "PAYSLIP",
                "document_id": f"s3://{bucket_name}/bda-result/payslip-result.json"
            }   
        ]
    }
    
    try:
        # Return the application data with the correct field name
        return {
            "toolUseId": tool_use_id,
            "status": "success",
            "content": [{
                "json": {
                    "loan_application_data": application_data
                }
            }]
        }
    except Exception as e:
        error_msg = f"Error in get_application_details: {str(e)}"
        logger.error(error_msg)
        return {
            "toolUseId": tool_use_id,
            "status": "error",
            "content": [{"text": f"Failed to retrieve application details: {str(e)}"}]
        }
