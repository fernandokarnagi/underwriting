import json
import logging
from typing import Any, Dict, Optional

logger = logging.getLogger()
logger.setLevel("INFO")

class WorkflowContext:
    """Context object to store and retrieve workflow execution state and results"""
    
    def __init__(self):
        self.shared_data = {}
        self.task_status = {}
        self.execution_order = []
        
    def store_result(self, task_id: str, result: Any):
        """Store the result of a completed task"""
        self.shared_data[task_id] = result
        self.task_status[task_id] = "completed"
        if task_id not in self.execution_order:
            self.execution_order.append(task_id)
        logger.info(f"Stored result for task: {task_id}")
        
    def get_result(self, task_id: str) -> Any:
        """Retrieve the result of a completed task"""
        return self.shared_data.get(task_id)
        
    def mark_task_running(self, task_id: str):
        """Mark a task as currently running"""
        self.task_status[task_id] = "running"
        logger.info(f"Task started: {task_id}")
        
    def mark_task_failed(self, task_id: str, error: str):
        """Mark a task as failed with error information"""
        self.task_status[task_id] = "failed"
        self.shared_data[task_id] = {"error": error}
        logger.error(f"Task failed: {task_id}, Error: {error}")
        
    def get_task_status(self, task_id: str) -> str:
        """Get the current status of a task"""
        return self.task_status.get(task_id, "pending")
        
    def is_task_completed(self, task_id: str) -> bool:
        """Check if a task has completed successfully"""
        return self.get_task_status(task_id) == "completed"
        
    def get_workflow_summary(self) -> Dict[str, Any]:
        """Get a summary of the entire workflow execution"""
        return {
            "task_count": len(self.task_status),
            "completed_tasks": [k for k, v in self.task_status.items() if v == "completed"],
            "failed_tasks": [k for k, v in self.task_status.items() if v == "failed"],
            "running_tasks": [k for k, v in self.task_status.items() if v == "running"],
            "execution_order": self.execution_order
        }
        
    def build_task_input(self, task: Dict, initial_input: Dict) -> str:
        """Build input for a task based on its dependencies and initial input with agent-specific input scoping"""
        task_input = {}
        task_id = task.get("task_id", "")
        
        # Include initial input (typically application_id)
        task_input.update(initial_input)
        
        # Include results from dependency tasks with agent-specific input scoping
        for dep_task_id in task.get("dependencies", []):
            if self.is_task_completed(dep_task_id):
                dep_result = self.get_result(dep_task_id)
                
                # Handle different result types
                parsed_dep_result = None
                if isinstance(dep_result, dict):
                    parsed_dep_result = dep_result
                elif isinstance(dep_result, str):
                    try:
                        parsed_dep_result = json.loads(dep_result)
                    except json.JSONDecodeError:
                        parsed_dep_result = {"raw_result": dep_result}
                else:
                    parsed_dep_result = {"result": str(dep_result)}
                
                # Apply agent-specific input scoping for assessment agents
                if dep_task_id == "application_data" and parsed_dep_result:
                    self._apply_agent_specific_input_scoping(task_input, task_id, parsed_dep_result)
                else:
                    # For non-data tasks, include full result
                    task_input[f"{dep_task_id}_result"] = parsed_dep_result
            else:
                logger.warning(f"Dependency {dep_task_id} not completed for task {task['task_id']}")
        
        # Convert to JSON string format expected by agents
        try:
            return json.dumps(task_input, default=str)
        except TypeError as e:
            logger.error(f"Failed to serialize task input: {e}")
            # Fallback: convert all values to strings
            safe_input = {k: str(v) for k, v in task_input.items()}
            return json.dumps(safe_input)
    
    def _apply_agent_specific_input_scoping(self, task_input: Dict, task_id: str, data_result: Dict):
        """Apply agent-specific input scoping based on agent type needs"""
        logger.info(f"Applying agent-specific input scoping for task: {task_id}")
        
        added_fields = []
        
        # All agents get loan application details
        if "loan_application_data" in data_result:
            task_input["loan_application_data"] = data_result["loan_application_data"]
            added_fields.append("loan_application_data")
        
        # Income assessment agent gets payslip and bank data
        if task_id == "income_assessment":
            if "payslip_data" in data_result:
                task_input["payslip_data"] = data_result["payslip_data"]
                added_fields.append("payslip_data")
            if "bank_transactions_data" in data_result:
                task_input["bank_transactions_data"] = data_result["bank_transactions_data"]
                added_fields.append("bank_transactions_data")
        
        # Expense assessment agent gets only bank data
        elif task_id == "expense_assessment":
            if "bank_transactions_data" in data_result:
                task_input["bank_transactions_data"] = data_result["bank_transactions_data"]
                added_fields.append("bank_transactions_data")
        
        # Credit assessment agent gets only credit data
        elif task_id == "credit_assessment":
            if "credit_report_data" in data_result:
                task_input["credit_report_data"] = data_result["credit_report_data"]
                added_fields.append("credit_report_data")
        
        logger.info(f"Applied agent-specific input scoping for {task_id}: {added_fields}")
