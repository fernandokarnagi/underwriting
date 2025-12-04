"""
Sample data generation for multi-agent loan underwriting workshop.

This module provides realistic sample data that matches the format of
real BDA output and production loan underwriting systems.
"""

from datetime import datetime, timedelta
from typing import Dict


def get_application_details() -> Dict:
    """
    Return loan application details (simulates loan origination database).
    
    In production, this would come from a loan origination system or CRM.
    """
    return {
        "application_id": "94c550eb-1d68-4438-9c8f-32f1123a9876",
        "application_date": "2025-01-15",
        "applicant_name": {
            "first_name": "John",
            "last_name": "Citizen"
        },
        "date_of_birth": "1985-03-15",
        "email": "john.citizen@email.com",
        "phone": "+61412345678",
        "address": {
            "street": "14 Darling Drive",
            "city": "Sydney",
            "state": "NSW",
            "postcode": "2000",
            "country": "Australia"
        },
        "employment_status": "Full-time",
        "employer": "Demo Company Pty Ltd",
        "employment_duration": "3 years 2 months",
        "position": "Manager",
        "annual_income": 120000.00,
        "loan_amount": 460000.00,
        "loan_purpose": "Home Purchase",
        "loan_term": 30,
        "property_value": 575000.00,
        "deposit_amount": 115000.00,
        "housing_status": "Renting",
        "dependents": 2,
        "monthly_expenses": {
            "rent": 2800.00,
            "utilities": 300.00,
            "groceries": 800.00,
            "transport": 400.00,
            "insurance": 250.00,
            "other": 500.00
        },
        "existing_debts": [
            {
                "type": "Credit Card",
                "balance": 5500.00,
                "minimum_payment": 165.00
            },
            {
                "type": "Car Loan",
                "balance": 18000.00,
                "minimum_payment": 420.00
            }
        ],
        "assets": [
            {
                "type": "Savings Account",
                "value": 125000.00
            },
            {
                "type": "Superannuation",
                "value": 85000.00
            },
            {
                "type": "Vehicle",
                "value": 25000.00
            }
        ]
    }


def get_payslip_bda_result() -> Dict:
    """
    Return realistic payslip BDA extraction result.
    
    This matches the actual format produced by AWS Bedrock Data Automation
    when processing payslip documents.
    """
    return {
        "document_id": "payslip-94c550eb-1d68-4438-9c8f-32f1123a9876",
        "processing_timestamp": "2025-01-20T10:30:00Z",
        "matched_blueprint": "Payslip",
        "document_class": "Payslip",
        "confidence_score": 0.95,
        "inference_result": {
            "PayPeriodStartDate": "01-01-2025",
            "PayPeriodEndDate": "31-01-2025",
            "PayDate": "05-02-2025",
            "EmployeeName": {
                "FirstName": "John",
                "LastName": "Citizen"
            },
            "EmployeeID": "EMP001234",
            "EmployeePosition": "Manager",
            "EmployerName": "Demo Company Pty Ltd",
            "EmployerABN": "12 345 678 901",
            "CurrentGrossPay": 10000.00,
            "YTDGrossPay": 10000.00,
            "CurrentNetPay": 7500.00,
            "YTDNetPay": 7500.00,
            "CurrentSuperannuationContribution": 1050.00,
            "YTDSuperannuationContribution": 1050.00,
            "CurrentIncomeTax": 1450.00,
            "YTDIncomeTax": 1450.00,
            "Deductions": [
                {
                    "Description": "Health Insurance",
                    "Amount": 150.00
                },
                {
                    "Description": "Union Fees",
                    "Amount": 25.00
                }
            ],
            "LeaveBalances": {
                "AnnualLeave": 120.5,
                "SickLeave": 76.0,
                "LongServiceLeave": 0.0
            }
        },
        "extraction_metadata": {
            "pages_processed": 2,
            "processing_time_ms": 1250,
            "model_version": "bedrock-data-automation-v1.2"
        }
    }


def get_bank_statement_bda_result() -> Dict:
    """
    Return realistic bank statement BDA extraction result.
    
    This includes transaction data that would typically come from
    Consumer Data Right (CDR) APIs or banking APIs.
    """
    # Generate realistic transaction data for the past month
    base_date = datetime(2025, 1, 1)
    transactions = []
    
    # Salary payment
    transactions.append({
        "date": "05/01/2025",
        "description": "Salary - Demo Company Pty Ltd",
        "debit": None,
        "credit": 7500.00,
        "balance": 12832.25
    })
    
    # Regular expenses throughout the month
    expense_data = [
        ("07/01/2025", "Rent Payment - Real Estate Agency", 2800.00),
        ("08/01/2025", "Woolworths Supermarket", 156.80),
        ("09/01/2025", "Shell Fuel", 85.50),
        ("10/01/2025", "Netflix Subscription", 16.99),
        ("12/01/2025", "Coles Supermarket", 142.30),
        ("14/01/2025", "Electricity Bill - Energy Australia", 180.45),
        ("15/01/2025", "Car Loan Payment - Bank", 420.00),
        ("16/01/2025", "Pharmacy - Chemist Warehouse", 45.60),
        ("18/01/2025", "Restaurant - Italian Bistro", 89.50),
        ("20/01/2025", "Gym Membership - Fitness First", 65.00),
        ("22/01/2025", "Credit Card Payment", 500.00),
        ("24/01/2025", "Uber Ride", 28.50),
        ("25/01/2025", "Woolworths Supermarket", 178.90),
        ("27/01/2025", "Insurance Premium - NRMA", 125.00),
        ("29/01/2025", "Coffee Shop", 12.80),
        ("30/01/2025", "Petrol - BP", 92.30)
    ]
    
    current_balance = 12832.25
    for date, description, amount in expense_data:
        current_balance -= amount
        transactions.append({
            "date": date,
            "description": description,
            "debit": amount,
            "credit": None,
            "balance": round(current_balance, 2)
        })
    
    return {
        "document_id": "bank-statement-94c550eb-1d68-4438-9c8f-32f1123a9876",
        "processing_timestamp": "2025-01-20T10:35:00Z",
        "matched_blueprint": "Bank-Statement",
        "document_class": "Bank-Statement",
        "confidence_score": 0.92,
        "inference_result": {
            "account_number": "111222333444",
            "account_holder_name": "John Citizen",
            "account_holder_address": "14 Darling Drive, Sydney NSW 2000",
            "bank_name": "Demo Bank",
            "bank_bsb": "123-456",
            "account_type": "Checking",
            "statement_start_date": "01/01/2025",
            "statement_end_date": "31/01/2025",
            "opening_balance": 5332.25,
            "closing_balance": round(current_balance, 2),
            "total_credits": 7500.00,
            "total_debits": sum(amount for _, _, amount in expense_data),
            "transaction_details": transactions
        },
        "extraction_metadata": {
            "pages_processed": 4,
            "processing_time_ms": 1850,
            "model_version": "bedrock-data-automation-v1.2"
        }
    }


def get_credit_report_data() -> Dict:
    """
    Return realistic credit report data.
    
    This simulates data that would come from credit bureau APIs
    (Equifax, Experian, etc.) in production systems.
    """
    return {
        "report_id": "CR-94c550eb-1d68-4438-9c8f-32f1123a9876",
        "report_date": "2025-01-20",
        "bureau": "Demo Credit Bureau",
        "personal_info": {
            "name": {
                "first_name": "John",
                "last_name": "Citizen"
            },
            "date_of_birth": "1985-03-15",
            "address": {
                "street": "14 Darling Drive",
                "city": "Sydney",
                "state": "NSW",
                "postcode": "2000"
            },
            "previous_addresses": [
                {
                    "street": "25 George Street",
                    "city": "Sydney",
                    "state": "NSW",
                    "postcode": "2000",
                    "date_range": "2020-2023"
                }
            ]
        },
        "credit_score": 742,
        "credit_score_range": "300-850",
        "credit_rating": "Good",
        "credit_accounts": [
            {
                "account_type": "Credit Card",
                "creditor": "Demo Bank Visa",
                "account_number": "****1234",
                "date_opened": "2020-05-15",
                "credit_limit": 8000.00,
                "current_balance": 5500.00,
                "payment_status": "Current",
                "payment_history": "Excellent",
                "utilization_rate": 0.69
            },
            {
                "account_type": "Auto Loan",
                "creditor": "Demo Finance Co",
                "account_number": "****5678",
                "date_opened": "2022-08-10",
                "original_amount": 35000.00,
                "current_balance": 18000.00,
                "payment_status": "Current",
                "payment_history": "Good",
                "monthly_payment": 420.00
            },
            {
                "account_type": "Personal Loan",
                "creditor": "Demo Credit Union",
                "account_number": "****9012",
                "date_opened": "2019-03-20",
                "original_amount": 15000.00,
                "current_balance": 0.00,
                "payment_status": "Closed - Paid",
                "payment_history": "Excellent",
                "date_closed": "2023-11-15"
            }
        ],
        "payment_history": [
            {
                "account": "Demo Bank Visa",
                "last_12_months": "000000000000",  # 0 = on time, 1 = 30 days late, etc.
                "late_payments_24_months": 0,
                "missed_payments_24_months": 0
            },
            {
                "account": "Demo Finance Co",
                "last_12_months": "000000000000",
                "late_payments_24_months": 1,
                "missed_payments_24_months": 0
            }
        ],
        "credit_inquiries": [
            {
                "date": "2024-11-15",
                "creditor": "Demo Mortgage Lender",
                "inquiry_type": "Hard",
                "purpose": "Mortgage Application"
            },
            {
                "date": "2024-08-22",
                "creditor": "Demo Bank",
                "inquiry_type": "Soft",
                "purpose": "Account Review"
            }
        ],
        "public_records": [],  # No bankruptcies, liens, etc.
        "credit_utilization": 0.34,  # Overall utilization across all accounts
        "length_of_credit_history": {
            "oldest_account": "2019-03-20",
            "newest_account": "2022-08-10",
            "average_age_months": 42
        },
        "credit_mix": [
            "Credit Cards",
            "Auto Loans",
            "Personal Loans"
        ],
        "risk_factors": [
            "High credit card utilization (69% on primary card)",
            "Recent mortgage inquiry may indicate additional debt"
        ],
        "positive_factors": [
            "No missed payments in 24 months",
            "Good payment history overall",
            "Successfully paid off personal loan",
            "Diverse credit mix"
        ]
    }