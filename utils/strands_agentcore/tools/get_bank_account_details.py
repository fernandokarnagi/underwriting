import json
import logging
from typing import Any
from strands.types.tools import ToolResult, ToolUse

logger = logging.getLogger()
logger.setLevel("INFO")

TOOL_SPEC = {
    "name": "get_bank_account_details",
    "description": "Retrieves CDR transaction data for an application",
    "inputSchema": {
        "json": {
            "type": "object",
            "properties": {
                "application_id": {
                    "type": "string",
                    "description": "The ID of the application to retrieve bank account information for"
                }
            },
            "required": ["application_id"]
        }
    }
}

def get_bank_account_details(tool: ToolUse, **kwargs: Any) -> ToolResult:
    tool_use_id = tool["toolUseId"]
    application_id = tool["input"]["application_id"]
    
    logger.info(f"Retrieving CDR transactions for application ID: {application_id}")
    
    # For now, returning hardcoded transaction data regardless of application_id
    # In a production environment, this would fetch actual data based on the application_id
    transaction_data = {
        "data": {
            "accountDetails": {
                "accountId": "111222333444",
                "accountHolder": "MR JOHN CITIZEN",
                "accountAddress": "14 DARLING DR, SYDNEY NSW 2000"
            },
            "transactions": [
                {
                    "date": "2025-01-04",
                    "description": "Opening balance",
                    "debit": None,
                    "credit": None,
                    "balance": 1000.00
                },
                {
                    "date": "2025-01-05",
                    "description": "Woolworths Sydney CBD",
                    "debit": 282.45,
                    "credit": None,
                    "balance": 717.55
                },
                {
                    "date": "2025-01-07",
                    "description": "7-Eleven Surry Hills",
                    "debit": 85.30,
                    "credit": None,
                    "balance": 632.25
                },
                {
                    "date": "2025-01-10",
                    "description": "Salary",
                    "debit": None,
                    "credit": 4200.00,
                    "balance": 4832.25
                },
                {
                    "date": "2025-01-12",
                    "description": "Telstra Bill",
                    "debit": 189.00,
                    "credit": None,
                    "balance": 4643.25
                },
                {
                    "date": "2025-01-15",
                    "description": "Bunnings Warehouse Alexandria",
                    "debit": 445.30,
                    "credit": None,
                    "balance": 4197.95
                },
                {
                    "date": "2025-01-16",
                    "description": "Coles Express Bondi",
                    "debit": 175.40,
                    "credit": None,
                    "balance": 4022.55
                },
                {
                    "date": "2025-01-18",
                    "description": "Event Cinemas George Street",
                    "debit": 148.50,
                    "credit": None,
                    "balance": 3874.05
                },
                {
                    "date": "2025-01-20",
                    "description": "Uber Eats Payment",
                    "debit": 92.95,
                    "credit": None,
                    "balance": 3781.10
                },
                {
                    "date": "2025-01-22",
                    "description": "Boost Juice Pitt Street Mall",
                    "debit": 28.95,
                    "credit": None,
                    "balance": 3752.15
                },
                {
                    "date": "2025-01-25",
                    "description": "Rebel Sport Bondi Junction",
                    "debit": 329.99,
                    "credit": None,
                    "balance": 3422.16
                },
                {
                    "date": "2025-01-28",
                    "description": "Medicare Rebate",
                    "debit": None,
                    "credit": 75.50,
                    "balance": 3497.66
                },
                {
                    "date": "2025-01-31",
                    "description": "Origin Energy",
                    "debit": 365.30,
                    "credit": None,
                    "balance": 3132.36
                },
                {
                    "date": "2025-02-01",
                    "description": "Rent Payment",
                    "debit": 650.00,
                    "credit": None,
                    "balance": 2482.36
                },
                {
                    "date": "2025-02-03",
                    "description": "JB Hi-Fi Broadway",
                    "debit": 399.00,
                    "credit": None,
                    "balance": 2083.36
                },
                {
                    "date": "2025-02-10",
                    "description": "Salary",
                    "debit": None,
                    "credit": 4200.00,
                    "balance": 6283.36
                },
                {
                    "date": "2025-02-12",
                    "description": "Menulog Payment",
                    "debit": 135.80,
                    "credit": None,
                    "balance": 6147.56
                },
                {
                    "date": "2025-02-14",
                    "description": "Dan Murphy's Randwick",
                    "debit": 258.75,
                    "credit": None,
                    "balance": 5888.81
                },
                {
                    "date": "2025-02-16",
                    "description": "Officeworks Ultimo",
                    "debit": 189.95,
                    "credit": None,
                    "balance": 5698.86
                },
                {
                    "date": "2025-02-18",
                    "description": "Myer Sydney CBD",
                    "debit": 425.00,
                    "credit": None,
                    "balance": 5273.86
                },
                {
                    "date": "2025-02-20",
                    "description": "BP Service Station",
                    "debit": 182.50,
                    "credit": None,
                    "balance": 5091.36
                },
                {
                    "date": "2025-02-22",
                    "description": "Grill'd Darlinghurst",
                    "debit": 82.90,
                    "credit": None,
                    "balance": 5008.46
                },
                {
                    "date": "2025-02-25",
                    "description": "Chemist Warehouse Newtown",
                    "debit": 165.20,
                    "credit": None,
                    "balance": 4843.26
                },
                {
                    "date": "2025-02-28",
                    "description": "Netflix Subscription",
                    "debit": 15.99,
                    "credit": None,
                    "balance": 4827.27
                },
                {
                    "date": "2025-03-01",
                    "description": "Rent Payment",
                    "debit": 650.00,
                    "credit": None,
                    "balance": 4177.27
                },
                {
                    "date": "2025-03-03",
                    "description": "Optus Bill",
                    "debit": 175.00,
                    "credit": None,
                    "balance": 4002.27
                },
                {
                    "date": "2025-03-05",
                    "description": "Kmart Broadway",
                    "debit": 334.50,
                    "credit": None,
                    "balance": 3667.77
                },
                {
                    "date": "2025-03-10",
                    "description": "Salary",
                    "debit": None,
                    "credit": 4200.00,
                    "balance": 7867.77
                },
                {
                    "date": "2025-03-12",
                    "description": "Apple Store Online",
                    "debit": 529.00,
                    "credit": None,
                    "balance": 7338.77
                },
                {
                    "date": "2025-03-15",
                    "description": "Fitness First Bondi Junction",
                    "debit": 164.95,
                    "credit": None,
                    "balance": 7173.82
                },
                {
                    "date": "2025-03-18",
                    "description": "Spotlight Moore Park",
                    "debit": 295.00,
                    "credit": None,
                    "balance": 6878.82
                },
                {
                    "date": "2025-03-20",
                    "description": "Uber Trip",
                    "debit": 88.45,
                    "credit": None,
                    "balance": 6790.37
                },
                {
                    "date": "2025-03-22",
                    "description": "David Jones Sydney CBD",
                    "debit": 425.00,
                    "credit": None,
                    "balance": 6365.37
                },
                {
                    "date": "2025-03-25",
                    "description": "Target Eastgardens",
                    "debit": 245.60,
                    "credit": None,
                    "balance": 6119.77
                },
                {
                    "date": "2025-03-28",
                    "description": "Pizza Hut Delivery",
                    "debit": 92.90,
                    "credit": None,
                    "balance": 6026.87
                },
                {
                    "date": "2025-03-30",
                    "description": "BWS Paddington",
                    "debit": 165.00,
                    "credit": None,
                    "balance": 5861.87
                },
                {
                    "date": "2025-04-01",
                    "description": "AGL Energy",
                    "debit": 195.30,
                    "credit": None,
                    "balance": 5666.57
                },
                {
                    "date": "2025-04-03",
                    "description": "Priceline Pharmacy",
                    "debit": 148.95,
                    "credit": None,
                    "balance": 5517.62
                },
                {
                    "date": "2025-04-04",
                    "description": "Closing balance",
                    "debit": None,
                    "credit": None,
                    "balance": 5517.62
                }
            ]
        }
    }
    
    try:
        # Return the transaction data with the correct field name
        return {
            "toolUseId": tool_use_id,
            "status": "success",
            "content": [{
                "json": {
                    "bank_transactions_data": transaction_data["data"]
                }
            }]
        }
    except Exception as e:
        error_msg = f"Error in get_cdr_transactions: {str(e)}"
        logger.error(error_msg)
        return {
            "toolUseId": tool_use_id,
            "status": "error",
            "content": [{"text": f"Failed to retrieve CDR transactions: {str(e)}"}]
        }
