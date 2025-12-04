import json
import logging
from typing import Dict, List, Any
from concurrent.futures import ThreadPoolExecutor, as_completed

from agents.agent_factory import AgentFactory
from agents.agent_config import AgentType, get_agent_config
from communication.callbacks import WebSocketCallbackManager
from communication.websocket_utils import send_thinking, send_completed, send_error
from workflow.workflow_context import WorkflowContext
from strands.types.tools import ToolResult
from strands.agent import AgentResult

logger = logging.getLogger()
logger.setLevel("INFO")

class WorkflowManager:
    """Manages workflow execution while preserving existing AgentFactory patterns"""
    
    def __init__(self):
        self.agents = {}  # Cache created agents
        
    def create_workflow_agent(self, agent_type: AgentType) -> Any:
        """Create agent using existing factory, preserve prompts from files"""
        print("in create workflow agent", agent_type)
        if agent_type not in self.agents:
            config = get_agent_config(agent_type)
            print("config", config)
            self.agents[agent_type] = AgentFactory.create_agent(
                agent_type=agent_type,
                callback_handler=None
            )
            logger.info(f"Created workflow agent for type: {agent_type}")
            print(f"Created workflow agent for type: {agent_type}")
        print("returning agent", self.agents[agent_type])
        return self.agents[agent_type]
    
    def execute_workflow(self, workflow_def: Dict, initial_input: Dict) -> str:
        print("Executing workflow!!")
        
        """Execute workflow with parallel processing where possible"""
        context = WorkflowContext()
        completed_tasks = set()
        failed_tasks = []  # Track failed tasks
        tasks_dict = {task["task_id"]: task for task in workflow_def["tasks"]}
        
        logger.info(f"Starting workflow execution with {len(tasks_dict)} tasks")
        print(f"Starting workflow execution with {len(tasks_dict)} tasks")
        
        while len(completed_tasks) < len(workflow_def["tasks"]):
            # Find tasks ready to execute (dependencies satisfied)
            ready_tasks = self._get_ready_tasks(workflow_def["tasks"], completed_tasks)
            print(f"Ready tasks: {ready_tasks}")
            
            if not ready_tasks:
                # Check if there are any failed tasks preventing progress
                failed_tasks_pending = [task_id for task_id in tasks_dict.keys() 
                              if context.get_task_status(task_id) == "failed"]
                
                # Find all tasks that were started but not completed and send completion messages
                for task in workflow_def["tasks"]:
                    task_id = task["task_id"]
                    if context.get_task_status(task_id) == "running":
                        # Ensure we send a completion message
                        agent_config = get_agent_config(task["agent_type"])
                        if failed_tasks_pending:
                            #send_error(agent_config.name, f"Task aborted due to workflow failure")
                            print(f"Task aborted due to workflow failure")
                        else:
                            #send_error(agent_config.name, "Task aborted due to workflow deadlock")
                            print(f"Task aborted due to workflow deadlock")
                        #send_completed(agent_config.name)
                        print(f"Task completed due to workflow failure")
                
                # Now raise the appropriate exception
                if failed_tasks_pending:
                    raise Exception(f"Workflow blocked by failed tasks: {failed_tasks_pending}")
                else:
                    raise Exception("Workflow deadlock: no tasks ready to execute")
            
            logger.info(f"Executing {len(ready_tasks)} parallel tasks: {[t['task_id'] for t in ready_tasks]}")
            
            # Execute ready tasks in parallel using ThreadPoolExecutor
            with ThreadPoolExecutor(max_workers=min(len(ready_tasks), 4)) as executor:
                # Submit all ready tasks
                future_to_task = {
                    executor.submit(self._execute_task, task, context, initial_input): task 
                    for task in ready_tasks
                }
                
                # Process completed tasks as they finish
                for future in as_completed(future_to_task):
                    task = future_to_task[future]
                    task_id = task["task_id"]
                    try:
                        result = future.result()
                        context.store_result(task_id, result)
                        completed_tasks.add(task_id)
                        logger.info(f"Task completed successfully: {task_id}")
                    except Exception as e:
                        context.mark_task_failed(task_id, str(e))
                        agent_config = get_agent_config(task["agent_type"])
                        logger.error(f"Agent: {agent_config.name} Task: {task_id} failed execution: {str(e)}")
                        failed_tasks.append(task_id)
        
        # Check if there were any failures and raise exception at the end
        if failed_tasks:
            raise Exception(f"Workflow completed with failed tasks: {failed_tasks}")
            
        # Return the final result
        final_result = context.get_result("final_recommendation")
        if final_result is None:
            # If no final_recommendation task, return summary of all results
            summary = context.get_workflow_summary()
            logger.info(f"Workflow completed. Summary: {summary}")
            return str(summary)
        
        logger.info("Workflow execution completed successfully")
        return str(final_result)
    
    def _get_ready_tasks(self, tasks: List[Dict], completed_tasks: set) -> List[Dict]:
        """Find tasks that are ready to execute (dependencies satisfied)"""
        ready_tasks = []
        
        for task in tasks:
            task_id = task["task_id"]
            
            # Skip if already completed
            if task_id in completed_tasks:
                continue
                
            # Check if all dependencies are satisfied
            dependencies = task.get("dependencies", [])
            if all(dep in completed_tasks for dep in dependencies):
                ready_tasks.append(task)
        
        # Sort by priority (higher priority first)
        ready_tasks.sort(key=lambda t: t.get("priority", 0), reverse=True)
        return ready_tasks
    
    def _extract_assessment_data(self, tool_results: List[ToolResult], agent_name: str) -> Dict:
        """
        Extract assessment data directly from tool results.
        Looks for tool results with content field containing assessment data.
        Raises an exception if no assessment data found.
        """
        # Track if we found any assessment result at all
        found_assessment_tool = False
        logger.info(f"DEBUG: {json.dumps(tool_results)}")
        
        for tool_result in tool_results:
            # Check for tool results with content field
            if "content" in tool_result:
                found_assessment_tool = True
                for content_item in tool_result.get("content", []):
                    if isinstance(content_item, dict) and "json" in content_item:
                        json_data = content_item["json"]
                        if "assessment" in json_data:
                            logger.info(f"Agent {agent_name}: Successfully extracted assessment data")
                            return json_data["assessment"]
        
        # Customize error message based on what was missing
        if not found_assessment_tool:
            error_message = f"Agent {agent_name}: No assessment tool result found in tool results"
        else:
            error_message = f"Agent {agent_name}: No assessment data found in tool results"
        
        logger.warning(error_message)
        raise Exception(error_message)
        
    def _extract_toolresult_data(self, agent: Any, agent_result: AgentResult, task_type: str, task_id: str, agent_name: str) -> Any:
        """Extract ToolResult data from agent's conversation history"""
        logger.info(f"Agent {agent_name}: Extracting data for task {task_id} with type {task_type}")

        # Get the agent's conversation history and extract tool results
        tool_results = []
        tools_called = []
        for message in agent.messages:
            if message.get("role") == "assistant":
                # Log tool uses
                for content_block in message.get("content", []):
                    if isinstance(content_block, dict) and "toolUse" in content_block:
                        tool_use = content_block["toolUse"]
                        tool_name = tool_use.get("name")
                        tools_called.append(tool_name)
                        print(f"!!! AGENT CALLED TOOL: {tool_name} with input: {tool_use.get('input')}")
                        logger.info(f"Agent {agent_name}: Called tool {tool_name} with input: {tool_use.get('input')}")

            if message.get("role") == "user":
                for content_block in message.get("content", []):
                    if isinstance(content_block, dict) and "toolResult" in content_block:
                        tool_results.append(content_block["toolResult"])

        print(f"!!! TOTAL TOOLS CALLED: {len(tools_called)} - {tools_called}")
        print(f"!!! TOTAL TOOL RESULTS: {len(tool_results)}")
        logger.info(f"Agent {agent_name}: Found {len(tool_results)} ToolResults in conversation history")
        logger.info(f"Agent {agent_name}: Tools called: {tools_called}")
        
        # Handle supervisor data retrieval tasks
        if task_type == "data_retrieval":
            return self._extract_supervisor_data(tool_results)
        
        # Handle assessment tasks
        elif task_type == "assessment":
            return self._extract_assessment_data(tool_results, agent_name)
        
        # Unknown task type
        else:
            raise Exception(f"Agent {agent_name}: Unsupported task type: {task_type}")
    
    def _extract_supervisor_data(self, tool_results: List[ToolResult]) -> Dict:
        """
        Extract comprehensive data from tool results found in conversation history.
        Raises an exception if any required fields are missing, which stops workflow execution.
        """
        supervisor_data = {}
        required_fields = [
            "loan_application_data", 
            "payslip_data", 
            "bank_transactions_data", 
            "credit_report_data"
        ]
        
        # Extract all available data fields
        for tool_result in tool_results:
            for content_item in tool_result.get("content", []):
                if isinstance(content_item, dict) and "json" in content_item:
                    json_data = content_item["json"]
                    for field in required_fields:
                        if field in json_data:
                            supervisor_data[field] = json_data[field]
        
        # Validate all required fields are present
        missing_fields = [field for field in required_fields if field not in supervisor_data]
        
        if missing_fields:
            error_message = f"Missing required data fields: {', '.join(missing_fields)}"
            logger.warning(error_message)
            raise Exception(error_message)
        
        logger.info(f"Successfully extracted all required supervisor data fields: {list(supervisor_data.keys())}")
        return supervisor_data
    
    def _execute_task(self, task: Dict, context: WorkflowContext, initial_input: Dict) -> Any:
        """Execute single task using existing AgentFactory"""
        print(f"Executing task {task['task_id']}")
        task_id = task["task_id"]
        agent_type = task["agent_type"]
        
        try:
            # Mark task as running
            context.mark_task_running(task_id)
            
            # Get agent configuration and send thinking status
            print(f"Sending thinking status for task {task_id}")
            agent_config = get_agent_config(agent_type)
            print(agent_config)
            
            print(f"Creating workflow agent")
            # Create agent using existing factory
            agent = self.create_workflow_agent(agent_type)
            
            print("build task input!!")
            # Build task input from dependencies + initial input
            task_input = context.build_task_input(task, initial_input)
            
            print(f"Executing task {task_id} with agent {agent_config.name}")
            logger.info(f"Executing task {task_id} with agent {agent_config.name}")
            
            print(f"Task input: {task_input}")
            # Execute the agent
            agent_result = agent(task_input)
            
            # Extract relevant data based on task type
            task_type = task.get("task_type", "")
            
            # Only extract data for specific task types
            if task_type in ["data_retrieval", "assessment"]:
                result = self._extract_toolresult_data(agent, agent_result, task_type, task_id, agent_config.name)
            else:
                # For other task types (like "compilation"), just return the raw agent result
                result = agent_result
            
            # Send completion status
            #send_completed(agent_config.name)
            print(f"Sending completed status for task {task_id}")
            
            return result
            
        except Exception as e:
            logger.error(f"Error executing task {task_id}: {str(e)}")
            print(f"!!! ERROR EXECUTING TASK {task_id}: {str(e)}")
            print(f"!!! ERROR TYPE: {type(e).__name__}")
            import traceback
            print(f"!!! TRACEBACK:\n{traceback.format_exc()}")
            agent_config = get_agent_config(agent_type)
            #send_error(agent_config.name, f"Task execution failed: {str(e)}")
            print(f"Sending error status for task {task_id}")
            #send_completed(agent_config.name)
            raise