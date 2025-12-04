"""
Workshop data utilities for multi-agent loan underwriting demo.
Handles data loading and mock services for the workshop.
"""

import json
import os
from typing import Dict, Optional

def create_loan_application(application_id: str) -> Dict:
    """Create sample loan application data."""
    return {
        "application_id": application_id,
        "applicant_name": {
            "first_name": "John",
            "last_name": "Citizen"
        },
        "loan_amount": 460000,
        "annual_income": 120000,
        "employment_status": "Full-time",
        "employer": "Demo Company Pty Ltd",
        "application_date": "2025-01-15",
        "loan_purpose": "Home Purchase"
    }

def load_nova_results() -> tuple:
    """
    Load results from 1-nova notebook processing.
    Returns: (bank_data, payslip_data) or (None, None) if files not found
    """
    bank_data = None
    payslip_data = None
    
    try:
        # Try current directory first, then notebooks directory
        try:
            with open('bank-statement-result.json', 'r') as f:
                bank_data = json.load(f)
        except FileNotFoundError:
            with open('notebooks/bank-statement-result.json', 'r') as f:
                bank_data = json.load(f)
        print("✓ Bank statement data loaded from 1-nova results")
    except FileNotFoundError:
        print("⚠️  bank-statement-result.json not found. Please run 1-nova notebook first.")
    
    try:
        # Try current directory first, then notebooks directory
        try:
            with open('payslip-result.json', 'r') as f:
                payslip_data = json.load(f)
        except FileNotFoundError:
            with open('notebooks/payslip-result.json', 'r') as f:
                payslip_data = json.load(f)
        print("✓ Payslip data loaded from 1-nova results")
    except FileNotFoundError:
        print("⚠️  payslip-result.json not found. Please run 1-nova notebook first.")
    
    return bank_data, payslip_data

def get_mock_credit_report(application_id: str) -> Dict:
    """
    Mock credit bureau API response.
    In production: This would integrate with Equifax, Experian, etc.
    """
    return {
        "application_id": application_id,
        "credit_score": 742,
        "credit_rating": "Good",
        "credit_utilization": 0.34,
        "total_credit_limit": 50000,
        "total_credit_used": 17000,
        "credit_accounts": [
            {
                "account_type": "Credit Card",
                "account_number": "****1234",
                "credit_limit": 25000,
                "current_balance": 8500,
                "payment_history": "Good",
                "account_age_months": 48
            },
            {
                "account_type": "Credit Card", 
                "account_number": "****5678",
                "credit_limit": 15000,
                "current_balance": 5100,
                "payment_history": "Excellent",
                "account_age_months": 24
            },
            {
                "account_type": "Personal Loan",
                "account_number": "****9012",
                "credit_limit": 10000,
                "current_balance": 3400,
                "payment_history": "Good",
                "account_age_months": 18
            }
        ],
        "credit_inquiries": [
            {
                "inquiry_date": "2024-12-15",
                "inquiry_type": "Hard",
                "creditor": "ABC Bank"
            },
            {
                "inquiry_date": "2024-11-20", 
                "inquiry_type": "Soft",
                "creditor": "Credit Monitoring Service"
            }
        ],
        "payment_history": {
            "on_time_payments": 0.95,
            "late_payments_30_days": 2,
            "late_payments_60_days": 0,
            "late_payments_90_days": 0
        },
        "report_date": "2025-01-15"
    }

# Global variables to store the data
_loan_data = None
_bank_data = None
_payslip_data = None

def get_loan_application_data(application_id: str) -> Dict:
    """Get loan application data for the given application ID."""
    global _loan_data
    if _loan_data is None:
        _loan_data = create_loan_application(application_id)
    return _loan_data

def get_payslip_data(application_id: str) -> Optional[Dict]:
    """Get payslip data for the given application ID."""
    global _payslip_data
    if _payslip_data is None:
        _, _payslip_data = load_nova_results()
    return _payslip_data

def get_bank_data(application_id: str) -> Optional[Dict]:
    """Get bank data for the given application ID."""
    global _bank_data
    if _bank_data is None:
        _bank_data, _ = load_nova_results()
    return _bank_data

def setup_workshop_data(application_id: str) -> tuple:
    """
    Complete workshop data setup.
    Returns: (loan_data, bank_data, payslip_data)
    """
    global _loan_data, _bank_data, _payslip_data
    
    # Create loan application
    loan_data = create_loan_application(application_id)
    _loan_data = loan_data
    
    # Save to file
    with open('loan-application.json', 'w') as f:
        json.dump(loan_data, f, indent=2)
    
    # Load Nova results
    bank_data, payslip_data = load_nova_results()
    _bank_data = bank_data
    _payslip_data = payslip_data
    
    print(f"✓ Workshop data setup complete for {application_id}")
    
    return loan_data, bank_data, payslip_data
