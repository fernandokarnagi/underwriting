import json
import logging
import boto3
from typing import Any
from strands.types.tools import ToolResult, ToolUse

logger = logging.getLogger()
logger.setLevel("INFO")

TOOL_SPEC = {
    "name": "get_document",
    "description": "Retrieves and parses JSON content from an Amazon S3 object using an S3 URI",
    "inputSchema": {
        "json": {
            "type": "object",
            "properties": {
                "s3_uri": {}
            },
            "required": ["s3_uri"]
        }
    }
}

def parse_s3_uri(s3_uri):
    """
    Parse an S3 URI into bucket name and key.
    
    Args:
        s3_uri (str): S3 URI in the format 's3://bucket-name/path/to/object'
        
    Returns:
        tuple: (bucket_name, object_key)
    """
    if not s3_uri.startswith('s3://'):
        raise ValueError(f"Invalid S3 URI format: {s3_uri}")
    
    # Remove the 's3://' prefix
    s3_path = s3_uri[5:]
    
    # Split the path into bucket and key
    parts = s3_path.split('/', 1)
    
    if len(parts) < 2:
        # There's only a bucket name, no key
        return parts[0], ''
    
    bucket_name = parts[0]
    object_key = parts[1]
    
    return bucket_name, object_key

def get_document(tool: ToolUse, **kwargs: Any) -> ToolResult:
    tool_use_id = tool["toolUseId"]
    s3_uri = tool["input"]["s3_uri"]

    print(f"!!! GET_DOCUMENT CALLED with S3 URI: {s3_uri}")
    logger.info(f"!!! GET_DOCUMENT CALLED with S3 URI: {s3_uri}")

    try:
        # Parse S3 URI
        bucket_name, object_key = parse_s3_uri(s3_uri)

        print(f"!!! Parsed bucket: {bucket_name}, key: {object_key}")

        # Use the boto3 client interface
        s3_client = boto3.client('s3')

        # Get the object content
        logger.info(f"Fetching document from {s3_uri}")
        print(f"!!! Fetching from S3...")
        response = s3_client.get_object(Bucket=bucket_name, Key=object_key)
        print(f"!!! S3 fetch successful")
        json_content = json.loads(response['Body'].read().decode('utf-8'))
        
        # Check if the document is a payslip
        is_payslip = False
        if "payslip" in s3_uri.lower() or object_key.lower().endswith("payslip-result.json"):
            is_payslip = True
            logger.info(f"Detected payslip document: {s3_uri}")
        
        # Return with appropriate field name
        if is_payslip:
            print(f"!!! Returning payslip_data")
            return {
                "toolUseId": tool_use_id,
                "status": "success",
                "content": [{
                    "json": {
                        "payslip_data": json_content
                    }
                }]
            }
        else:
            print(f"!!! Returning generic document data")
            return {
                "toolUseId": tool_use_id,
                "status": "success",
                "content": [{"json": json_content}]
            }
    except Exception as e:
        error_msg = f"Error in get_document: {str(e)}"
        print(f"!!! ERROR in get_document: {str(e)}")
        logger.error(error_msg)
        return {
            "toolUseId": tool_use_id,
            "status": "error",
            "content": [{"text": f"Failed to fetch document from {s3_uri}: {str(e)}"}]
        }
