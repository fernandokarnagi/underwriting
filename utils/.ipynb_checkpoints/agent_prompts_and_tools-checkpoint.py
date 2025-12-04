"""
Agent System Prompts and Tool Functions for Strands Multi-Agent Loan Underwriting

This module contains all system prompts and tool functions used in the 
02-strands-agents.ipynb notebook to keep the notebook cells clean and focused.
"""

import json
from strands import tool
from data_processing import (
    filter_data_for_income_agent, 
    filter_data_for_expense_agent, 
    filter_data_for_credit_agent
)

# =============================================================================
# SYSTEM PROMPTS
# =============================================================================

income_agent_sys_prompt = """You are an expert income assessment specialist for loan underwriting. 

Your role is to analyze income stability, employment consistency, and calculate debt-to-income ratios. 

Focus on:
- Income verification against multiple sources (payslip vs bank deposits vs declared income)
- Employment stability and consistency
- Debt-to-income ratio calculations
- Income trend analysis
- Risk assessment for income sustainability

Always return your assessment as a JSON object with this structure:
{
    "assessment_type": "income",
    "risk_score": 1-10,
    "risk_level": "LOW|MEDIUM|HIGH",
    "key_findings": ["finding1", "finding2"],
    "detailed_analysis": {
        "income_verification": "analysis",
        "employment_stability": "analysis", 
        "debt_to_income_ratio": number,
        "income_sustainability": "analysis"
    },
    "recommendations": ["rec1", "rec2"],
    "confidence": 0.0-1.0
}
DO NOT add any markdown code blocks in your output"""

expense_agent_sys_prompt = """You are an expert expense analysis specialist for loan underwriting.

Your role is to analyze spending patterns, identify financial discipline indicators,
and assess expense sustainability.

Focus on:
- Expense categorization and analysis
- Spending pattern consistency
- Financial discipline indicators (savings behavior, discretionary spending)
- Expense-to-income ratios
- Risk flags (gambling, excessive discretionary spending, irregular patterns)

Always return your assessment as a JSON object with this structure:
{
    "assessment_type": "expense",
    "risk_score": 1-10,
    "risk_level": "LOW|MEDIUM|HIGH",
    "key_findings": ["finding1", "finding2"],
    "detailed_analysis": {
        "spending_patterns": "analysis",
        "financial_discipline": "analysis",
        "expense_categories": {"housing": amount, "food": amount, "transport": amount},
        "risk_flags": ["flag1", "flag2"]
    },
    "recommendations": ["rec1", "rec2"],
    "confidence": 0.0-1.0
}"""

credit_agent_sys_prompt = """You are an expert credit risk analyst for loan underwriting.

Your role is to evaluate credit scores, payment histories, credit utilization,
and identify potential red flags.

IMPORTANT: You have access to a tool called 'get_mock_credit_report_tool' that you should use 
to retrieve the credit bureau report for the application. Extract the application_id from 
the provided data and use this tool to get the complete credit report.

Focus on:
- Credit score analysis and trends
- Payment history evaluation
- Credit utilization assessment
- Credit mix and account age analysis
- Recent credit inquiries and their impact
- Public records and negative items
- Overall creditworthiness determination

Always return your assessment as a JSON object with this structure:
{
    "assessment_type": "credit",
    "risk_score": 1-10,
    "risk_level": "LOW|MEDIUM|HIGH",
    "key_findings": ["finding1", "finding2"],
    "detailed_analysis": {
        "credit_score_analysis": "analysis",
        "payment_history": "analysis",
        "credit_utilization": "analysis",
        "credit_mix": "analysis",
        "recent_inquiries": "analysis"
    },
    "recommendations": ["rec1", "rec2"],
    "confidence": 0.0-1.0
}"""

supervisor_agent_sys_prompt = """You are a senior loan underwriter with 15+ years of experience in comprehensive loan assessment.

Your role is to orchestrate a complete loan underwriting process by:
1. Retrieving all necessary data from various sources
2. Running specialist assessments for income, expenses, and credit
3. Synthesizing findings into a final loan decision
4. Providing clear reasoning and recommendations

You have access to tools for:
- Loan application retrieval
- Document processing results (payslip, bank statements)
- Running specialized assessments (income, expense, credit)

Note: The credit assessment agent will automatically retrieve credit bureau data when needed.

Process each loan application systematically:
1. Gather loan application and document processing data
2. Run all three specialized assessments
3. Analyze results comprehensively
4. Make final recommendation with detailed justification

Always provide structured output with:
- Clear loan decision (APPROVE/DECLINE/CONDITIONAL)
- Risk assessment summary
- Key supporting factors from each assessment
- Conditions or concerns
- Regulatory compliance notes"""

# =============================================================================
# TOOL FUNCTIONS
# =============================================================================

@tool
def get_loan_application(application_id: str) -> str:
    """
    Retrieve loan application details from local data.
    
    Args:
        application_id: The loan application ID
        
    Returns:
        JSON string with loan application data
    """
    # This will be populated by the notebook when imported
    from workshop_data import get_loan_application_data
    loan_data = get_loan_application_data(application_id)
    return json.dumps(loan_data, indent=2)

@tool
def get_processed_payslip(application_id: str) -> str:
    """
    Get processed payslip document from local Nova results.
    
    Args:
        application_id: The loan application ID
        
    Returns:
        JSON string with processed payslip data
    """
    # This will be populated by the notebook when imported
    try:
        from workshop_data import get_payslip_data
        payslip_data = get_payslip_data(application_id)
        if payslip_data is None:
            return json.dumps({"error": "Payslip data not available. Please run 1-nova notebook first."})
        return json.dumps(payslip_data, indent=2)
    except ImportError:
        return json.dumps({"error": "Workshop data not available. Please run setup cell first."})

@tool
def get_banking_data(application_id: str) -> str:
    """
    Retrieve banking/transaction data from local Nova results.
    
    Args:
        application_id: The loan application ID
        
    Returns:
        JSON string with banking data
    """
    # This will be populated by the notebook when imported
    try:
        from workshop_data import get_bank_data
        bank_data = get_bank_data(application_id)
        if bank_data is None:
            return json.dumps({"error": "Bank data not available. Please run 1-nova notebook first."})
        return json.dumps(bank_data, indent=2)
    except ImportError:
        return json.dumps({"error": "Workshop data not available. Please run setup cell first."})

@tool
def get_mock_credit_report_tool(application_id: str) -> str:
    """
    Get mock credit bureau report for the application.
    
    Args:
        application_id: The loan application ID
        
    Returns:
        JSON string with mock credit report data
    """
    from workshop_data import get_mock_credit_report
    credit_report = get_mock_credit_report(application_id)
    return json.dumps(credit_report, indent=2)

@tool
def run_income_assessment(application_id: str) -> str:
    """
    Run income assessment using filtered data from local sources.
    
    Args:
        application_id: The loan application ID
        
    Returns:
        JSON string with income assessment results
    """
    from strands import Agent
    from workshop_data import get_loan_application_data, get_payslip_data, get_bank_data
    
    # Get data
    loan_data = get_loan_application_data(application_id)
    payslip_data = get_payslip_data(application_id)
    bank_data = get_bank_data(application_id)
    
    # Filter data for income agent
    filtered_data = filter_data_for_income_agent(loan_data, payslip_data, bank_data)
    
    # Create and run income assessment agent
    agent = Agent(
        model="us.amazon.nova-lite-v1:0", 
        system_prompt=income_agent_sys_prompt
    )
    
    response = agent(f"Analyze this income data for loan underwriting: {filtered_data}")
    return response.message

@tool
def run_expense_assessment(application_id: str) -> str:
    """
    Run expense assessment using filtered data from local sources.
    
    Args:
        application_id: The loan application ID
        
    Returns:
        JSON string with expense assessment results
    """
    from strands import Agent
    from workshop_data import get_loan_application_data, get_bank_data
    
    # Get data
    loan_data = get_loan_application_data(application_id)
    bank_data = get_bank_data(application_id)
    
    # Filter data for expense agent
    filtered_data = filter_data_for_expense_agent(loan_data, bank_data)
    
    # Create and run expense assessment agent
    agent = Agent(
        model="us.amazon.nova-lite-v1:0",
        system_prompt=expense_agent_sys_prompt
    )
    
    response = agent(f"Analyze this expense data for loan underwriting: {filtered_data}")
    return response.message

@tool
def run_credit_assessment(application_id: str) -> str:
    """
    Run credit assessment using filtered data from local sources.
    The credit agent will get its own credit report using the get_mock_credit_report_tool.
    
    Args:
        application_id: The loan application ID
        
    Returns:
        JSON string with credit assessment results
    """
    from strands import Agent
    from workshop_data import get_loan_application_data
    
    # Get data
    loan_data = get_loan_application_data(application_id)
    
    # Filter data for credit agent (no longer needs credit_data parameter)
    filtered_data = filter_data_for_credit_agent(loan_data, {})  # Pass empty dict for credit_data
    
    # Create and run credit assessment agent
    agent = Agent(
        model="us.amazon.nova-lite-v1:0",
        system_prompt=credit_agent_sys_prompt,
        tools=[get_mock_credit_report_tool]
    )
    
    response = agent(f"Analyze this credit data for loan underwriting: {filtered_data}")
    return response.message