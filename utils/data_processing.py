"""
Data processing utilities for multi-agent loan underwriting workshop.

This module provides functions to filter and format data for different
assessment agents, ensuring each agent receives only the relevant information
for their specialized analysis.
"""

import json
from typing import Dict, Any


def filter_data_for_income_agent(application_data: Dict, payslip_data: Dict, bank_data: Dict) -> str:
    """
    Filter and format data for income assessment agent.
    
    The income agent needs employment details, salary information, and
    income-related bank transactions to assess income stability and
    calculate debt-to-income ratios.
    
    Args:
        application_data: Loan application details
        payslip_data: BDA processed payslip data
        bank_data: Bank account and transaction data
        
    Returns:
        str: JSON string with filtered data for income analysis
    """
    # Extract relevant application details
    filtered_app = {
        'applicant_name': application_data.get('applicant_name'),
        'loan_amount': application_data.get('loan_amount'),
        'loan_purpose': application_data.get('loan_purpose'),
        'employment_status': application_data.get('employment_status'),
        'employer': application_data.get('employer'),
        'employment_duration': application_data.get('employment_duration'),
        'declared_income': application_data.get('annual_income')
    }
    
    # Extract payslip information
    payslip_info = {}
    if payslip_data and 'inference_result' in payslip_data:
        result = payslip_data['inference_result']
        payslip_info = {
            'employee_name': result.get('EmployeeName'),
            'employer_name': result.get('EmployerName'),
            'position': result.get('EmployeePosition'),
            'pay_period_start': result.get('PayPeriodStartDate'),
            'pay_period_end': result.get('PayPeriodEndDate'),
            'current_gross_pay': result.get('CurrentGrossPay'),
            'ytd_gross_pay': result.get('YTDGrossPay'),
            'current_net_pay': result.get('CurrentNetPay'),
            'ytd_net_pay': result.get('YTDNetPay'),
            'superannuation': result.get('CurrentSuperannuationContribution'),
            'income_tax': result.get('CurrentIncomeTax')
        }
    
    # Extract income-related bank transactions
    income_transactions = []
    if bank_data and 'inference_result' in bank_data and 'transaction_details' in bank_data['inference_result']:
        for transaction in bank_data['inference_result']['transaction_details']:
            # Filter for income-related transactions (credits that look like salary)
            if (transaction.get('credit') and 
                any(keyword in transaction.get('description', '').lower() 
                    for keyword in ['salary', 'wage', 'pay', 'income', 'deposit'])):
                income_transactions.append({
                    'date': transaction.get('date'),
                    'description': transaction.get('description'),
                    'amount': transaction.get('credit'),
                    'balance': transaction.get('balance')
                })
    
    filtered_data = {
        'application_details': filtered_app,
        'payslip_data': payslip_info,
        'income_transactions': income_transactions,
        'analysis_focus': 'income_stability_and_debt_ratios'
    }
    
    return json.dumps(filtered_data, indent=2)


def filter_data_for_expense_agent(application_data: Dict, bank_data: Dict) -> str:
    """
    Filter and format data for expense assessment agent.
    
    The expense agent needs transaction history to analyze spending patterns,
    identify financial discipline indicators, and assess expense sustainability.
    
    Args:
        application_data: Loan application details
        bank_data: Bank account and transaction data
        
    Returns:
        str: JSON string with filtered data for expense analysis
    """
    # Extract relevant application details
    filtered_app = {
        'applicant_name': application_data.get('applicant_name'),
        'loan_amount': application_data.get('loan_amount'),
        'dependents': application_data.get('dependents'),
        'housing_status': application_data.get('housing_status'),
        'declared_expenses': application_data.get('monthly_expenses')
    }
    
    # Extract all debit transactions for expense analysis
    expense_transactions = []
    account_info = {}
    
    if bank_data and 'inference_result' in bank_data:
        result = bank_data['inference_result']
        
        # Account information
        account_info = {
            'account_holder': result.get('account_holder_name'),
            'account_type': result.get('account_type'),
            'statement_period': {
                'start': result.get('statement_start_date'),
                'end': result.get('statement_end_date')
            }
        }
        
        # Extract expense transactions (debits)
        if 'transaction_details' in result:
            for transaction in result['transaction_details']:
                if transaction.get('debit'):
                    expense_transactions.append({
                        'date': transaction.get('date'),
                        'description': transaction.get('description'),
                        'amount': transaction.get('debit'),
                        'balance': transaction.get('balance'),
                        'category': _categorize_expense(transaction.get('description', ''))
                    })
    
    filtered_data = {
        'application_details': filtered_app,
        'account_info': account_info,
        'expense_transactions': expense_transactions,
        'analysis_focus': 'spending_patterns_and_financial_discipline'
    }
    
    return json.dumps(filtered_data, indent=2)


def filter_data_for_credit_agent(application_data: Dict, credit_data: Dict) -> str:
    """
    Filter and format data for credit assessment agent.
    
    The credit agent needs credit history, scores, and payment patterns
    to evaluate creditworthiness and identify potential red flags.
    
    Args:
        application_data: Loan application details
        credit_data: Credit report data
        
    Returns:
        str: JSON string with filtered data for credit analysis
    """
    # Extract relevant application details
    filtered_app = {
        'application_id': application_data.get('application_id'),  # Add this line
        'applicant_name': application_data.get('applicant_name'),
        'loan_amount': application_data.get('loan_amount'),
        'loan_purpose': application_data.get('loan_purpose'),
        'existing_debts': application_data.get('existing_debts')
    }
    
    # Extract credit report information
    credit_info = {
        'personal_info': credit_data.get('personal_info', {}),
        'credit_score': credit_data.get('credit_score'),
        'credit_accounts': credit_data.get('credit_accounts', []),
        'payment_history': credit_data.get('payment_history', []),
        'credit_inquiries': credit_data.get('credit_inquiries', []),
        'public_records': credit_data.get('public_records', []),
        'credit_utilization': credit_data.get('credit_utilization'),
        'length_of_credit_history': credit_data.get('length_of_credit_history')
    }
    
    filtered_data = {
        'application_details': filtered_app,
        'credit_report': credit_info,
        'analysis_focus': 'credit_risk_and_payment_behavior'
    }
    
    return json.dumps(filtered_data, indent=2)


def parse_agent_response(response: str) -> Dict:
    """
    Parse and structure agent response for downstream processing.
    
    Args:
        response: Raw agent response string
        
    Returns:
        Dict: Structured assessment result
    """
    try:
        # Try to parse as JSON first
        return json.loads(response)
    except json.JSONDecodeError:
        # If not valid JSON, create structured response from text
        return {
            'assessment_type': 'unknown',
            'risk_score': 5,  # Default medium risk
            'risk_level': 'MEDIUM',
            'raw_response': response,
            'key_findings': [response[:200] + '...' if len(response) > 200 else response],
            'confidence': 0.5,
            'error': 'Response was not in expected JSON format'
        }


def _categorize_expense(description: str) -> str:
    """
    Categorize expense transaction based on description.
    
    Args:
        description: Transaction description
        
    Returns:
        str: Expense category
    """
    description_lower = description.lower()
    
    # Housing expenses
    if any(keyword in description_lower for keyword in ['rent', 'mortgage', 'property', 'utilities', 'electricity', 'gas', 'water']):
        return 'housing'
    
    # Transportation
    elif any(keyword in description_lower for keyword in ['fuel', 'petrol', 'gas station', 'parking', 'toll', 'uber', 'taxi', 'transport']):
        return 'transportation'
    
    # Food and dining
    elif any(keyword in description_lower for keyword in ['supermarket', 'grocery', 'restaurant', 'cafe', 'food', 'dining']):
        return 'food_dining'
    
    # Shopping and retail
    elif any(keyword in description_lower for keyword in ['shop', 'retail', 'store', 'amazon', 'ebay', 'clothing']):
        return 'shopping'
    
    # Healthcare
    elif any(keyword in description_lower for keyword in ['medical', 'doctor', 'pharmacy', 'health', 'dental']):
        return 'healthcare'
    
    # Entertainment
    elif any(keyword in description_lower for keyword in ['entertainment', 'movie', 'cinema', 'gym', 'fitness', 'subscription']):
        return 'entertainment'
    
    # Financial services
    elif any(keyword in description_lower for keyword in ['bank', 'fee', 'interest', 'loan', 'credit', 'insurance']):
        return 'financial_services'
    
    # Default category
    else:
        return 'other'


def calculate_summary_statistics(transactions: list) -> Dict[str, Any]:
    """
    Calculate summary statistics for transaction data.
    
    Args:
        transactions: List of transaction dictionaries
        
    Returns:
        Dict: Summary statistics
    """
    if not transactions:
        return {
            'total_amount': 0,
            'transaction_count': 0,
            'average_amount': 0,
            'max_amount': 0,
            'min_amount': 0
        }
    
    amounts = [float(t.get('amount', 0)) for t in transactions if t.get('amount')]
    
    return {
        'total_amount': sum(amounts),
        'transaction_count': len(transactions),
        'average_amount': sum(amounts) / len(amounts) if amounts else 0,
        'max_amount': max(amounts) if amounts else 0,
        'min_amount': min(amounts) if amounts else 0
    }