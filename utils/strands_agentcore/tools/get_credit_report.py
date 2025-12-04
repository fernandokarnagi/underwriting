import json
import logging
from typing import Any
from strands.types.tools import ToolResult, ToolUse

logger = logging.getLogger()
logger.setLevel("INFO")

TOOL_SPEC = {
    "name": "get_credit_report",
    "description": "Retrieves application details for a loan application",
    "inputSchema": {
        "json": {
            "type": "object",
            "properties": {
                "application_id": {
                    "type": "string",
                    "description": "The id of the loan application"
                }
            },
            "required": ["application_id"]
        }
    }
}

def get_credit_report(tool: ToolUse, **kwargs: Any) -> ToolResult:
    tool_use_id = tool["toolUseId"]
    application_id = tool["input"]["application_id"]
    
    logger.info(f"Retrieving application details for application ID: {application_id}")
    
    # For now, returning hardcoded report data regardless of application_id
    # In a production environment, this would fetch actual data based on the application_id
    report_data = {
      "reportId": "CR-2025-5678",
      "consumer": {
        "personalInfo": {
          "name": {
            "firstName": "John",
            "middleName": "",
            "lastName": "Citizen"
          },
          "dateOfBirth": "1990-04-15",
          "addresses": [
            {
              "addressType": "CURRENT",
              "streetAddress": "14 Darling Drive",
              "city": "SYDNEY",
              "state": "NSW",
              "postalCode": "2000",
              "dateReported": "2023-06-15"
            }
          ]
        }
      },
      "creditSummary": {
        "score": 680,
        "scoreRange": {
          "min": 300,
          "max": 850
        }
      },
      "creditInformation": [
        {
          "accountId": "FNB4432",
          "creditorName": "FIRST NATIONAL BANK",
          "accountType": "MORTGAGE",
          "accountDesignator": "INDIVIDUAL",
          "openDate": "2022-06-15",
          "accountStatus": "CURRENT",
          "terms": {
            "creditLimit": 500000,
            "loanType": "Variable",
            "loanTermMonths": 360,
            "repaymentArrangement": "Principal and Interest to be paid in full"
          },
          "paymentHistory": {
            "startDate": "2024-12-01",
            "endDate": "2025-05-31",
            "months": [
              {"date": "2025-05", "status": "CURRENT"},
              {"date": "2025-04", "status": "CURRENT"},
              {"date": "2025-03", "status": "CURRENT"},
              {"date": "2025-02", "status": "CURRENT"},
              {"date": "2025-01", "status": "CURRENT"},
              {"date": "2024-12", "status": "CURRENT"}
            ]
          }
        },
        {
          "accountId": "PB2025",
          "creditorName": "PACIFIC BANK",
          "accountType": "CREDIT_CARD",
          "accountDesignator": "INDIVIDUAL",
          "openDate": "2023-01-10",
          "accountStatus": "CURRENT",
          "terms": {
            "creditLimit": 15000,
            "loanType": "Revolving",
            "loanTermMonths": None,
            "repaymentArrangement": None
          },
          "paymentHistory": {
            "startDate": "2024-12-01",
            "endDate": "2025-05-31",
            "months": [
              {"date": "2025-05", "status": "CURRENT"},
              {"date": "2025-04", "status": "CURRENT"},
              {"date": "2025-03", "status": "CURRENT"},
              {"date": "2025-02", "status": "30_DAYS_LATE"},
              {"date": "2025-01", "status": "CURRENT"},
              {"date": "2024-12", "status": "CURRENT"}
            ]
          }
        }
      ],
      "inquiries": [
        {
          "inquiryId": "INQ-2025-001",
          "date": "2025-05-01",
          "inquiryType": "CREDIT_APPLICATION",
          "subscriberName": "PACIFIC BANK",
          "purpose": "CREDIT_CARD",
          "amount": 15000
        },
        {
          "inquiryId": "INQ-2025-002",
          "date": "2025-03-15",
          "inquiryType": "CREDIT_APPLICATION",
          "subscriberName": "DEMO BANK",
          "purpose": "HOME_LOAN",
          "amount": 500000
        }
      ]
    }
    
    try:
        # Return the credit report data with the correct field name
        return {
            "toolUseId": tool_use_id,
            "status": "success",
            "content": [{
                "json": {
                    "credit_report_data": report_data
                }
            }]
        }
    except Exception as e:
        error_msg = f"Error in get_credit_report: {str(e)}"
        logger.error(error_msg)
        return {
            "toolUseId": tool_use_id,
            "status": "error",
            "content": [{"text": f"Failed to retrieve application details: {str(e)}"}]
        }
