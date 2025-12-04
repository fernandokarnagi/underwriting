from agents.agent_config import AgentType

def _get_agent_type_by_name(name: str):
    """Helper function to get AgentType by name, handling dynamic enum creation"""
    return getattr(AgentType, name)

def get_loan_assessment_workflow():
    """Get the loan assessment workflow definition with proper AgentType references"""
    return {
        "workflow_id": "loan_assessment",
        "description": "Multi-agent workflow for home loan refinancing assessment",
        "tasks": [
            {
                "task_id": "application_data",
                "description": "Retrieve loan application details",
                "agent_type": _get_agent_type_by_name("SUPERVISOR"),
                "task_type": "data_retrieval",
                "dependencies": [],
                "priority": 5,
                "tools_subset": ["get_application_details"]  # Limit supervisor to just data retrieval
            },
            {
                "task_id": "income_assessment",
                "description": "Analyze income from payslip and bank transactions",
                "agent_type": _get_agent_type_by_name("INCOME_ASSESSMENT"),
                "task_type": "assessment",
                "dependencies": ["application_data"],
                "priority": 4
            },
            {
                "task_id": "expense_assessment",
                "description": "Analyze expense patterns from bank transactions",
                "agent_type": _get_agent_type_by_name("EXPENSE_ASSESSMENT"),
                "task_type": "assessment",
                "dependencies": ["application_data"],
                "priority": 4
            },
            {
                "task_id": "credit_assessment",
                "description": "Evaluate creditworthiness from credit report",
                "agent_type": _get_agent_type_by_name("CREDIT_ASSESSMENT"),
                "task_type": "assessment",
                "dependencies": ["application_data"],
                "priority": 4
            },
            {
                "task_id": "final_recommendation",
                "description": "Compile all assessments and provide loan recommendation",
                "agent_type": _get_agent_type_by_name("SUPERVISOR"),
                "task_type": "compilation",
                "dependencies": ["income_assessment", "expense_assessment", "credit_assessment"],
                "priority": 1
            }
        ]
    }
