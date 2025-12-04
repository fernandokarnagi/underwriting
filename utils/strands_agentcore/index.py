import json
import logging

from agents.agent_config import AgentType, get_agent_config
from utils.error_utils import handle_error
from workflow.workflow_manager import WorkflowManager
from workflow.loan_assessment_workflow import get_loan_assessment_workflow
from bedrock_agentcore import BedrockAgentCoreApp



def invocation(event):
    """Lambda handler function"""
    logger.info(f"Event received: {json.dumps(event)}")

    # Get the supervisor config outside the try block to use in exception handling
    supervisor_config = get_agent_config(getattr(AgentType, 'SUPERVISOR'))

    try:
        # Validate the event is a dictionary
        if not isinstance(event, dict):
            logger.error("Event is not a valid JSON object")
            return {
                'statusCode': 400,
                'body': 'Event must be a valid JSON object'
            }

        # Validate it contains the required application_id field
        if 'application_id' not in event:
            logger.error("Missing required application_id in event")
            return {
                'statusCode': 400,
                'body': 'Missing required application_id in event'
            }

        logger.info(f"Processing application_id: {event['application_id']}")

        # Create workflow manager and execute workflow
        workflow_manager = WorkflowManager()
        workflow_definition = get_loan_assessment_workflow()

        # Process the request using workflow (enables parallel processing)
        result = workflow_manager.execute_workflow(
            workflow_definition,
            initial_input=event
        )

        return result

    except Exception as e:
        return handle_error(e, supervisor_config.name, "Error in handler")


def testing(payload):
    return payload

app = BedrockAgentCoreApp()

logger = logging.getLogger()
logger.setLevel("INFO")

@app.entrypoint
def agent_invocation(payload, context):
    print("payload \n\n ", payload)
    results = invocation(event=payload)
    #results = testing(payload)
    return results


if __name__ == "__main__":
    app.run()