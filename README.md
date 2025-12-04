# Multi-Agent Loan Underwriting Workshop

This workshop demonstrates the **Agents-as-Tools** pattern using AWS Strands Agents SDK for comprehensive loan underwriting. Participants will learn to build specialized assessment agents and orchestrate them with a supervisor agent for real-world loan underwriting decisions.

## 🎯 Learning Objectives

- Understand the Agents-as-Tools pattern in multi-agent systems
- Create specialized assessment agents for different aspects of loan underwriting
- Build a supervisor agent that orchestrates multiple specialist agents
- Work with realistic loan underwriting data from multiple sources
- Learn production deployment patterns for multi-agent systems

## 🏗️ Architecture Overview

```
Supervisor Agent
├── Data Retrieval Tools (simulate production systems)
│   ├── get_application_details()    # Loan origination database
│   ├── get_document_from_s3()       # Document processing results
│   ├── get_bank_account_details()   # CDR/Banking APIs
│   └── get_credit_report()          # Credit bureau APIs
└── Assessment Agent Tools
    ├── income_assessment_agent()    # Income stability analysis
    ├── expense_assessment_agent()   # Spending pattern analysis
    └── credit_assessment_agent()    # Credit risk evaluation
```

## 📁 Project Structure

```
Workshop-Updated/
├── notebooks/
│   └── multi-agent-loan-underwriting.ipynb    # Main workshop notebook
├── utils/
│   ├── __init__.py
│   ├── s3_operations.py                       # S3 and data retrieval utilities
│   ├── data_processing.py                     # Data filtering and processing
│   └── sample_data.py                         # Realistic sample data generation
└── data/
    ├── applications/                          # Loan application data
    ├── bda-results/                          # BDA processed documents
    ├── bank-data/                            # Bank transaction data
    └── credit-reports/                       # Credit bureau reports
```

## 🚀 Getting Started

### Prerequisites

- Python 3.9+
- AWS CLI configured with appropriate permissions
- Jupyter Notebook environment
- AWS Strands Agents SDK access

### Installation

1. **Clone or navigate to the Workshop-Updated directory**
   ```bash
   cd Workshop-Updated
   ```

2. **Install required packages**
   ```bash
   pip install strands boto3 jupyter
   ```

3. **Launch Jupyter Notebook**
   ```bash
   jupyter notebook notebooks/multi-agent-loan-underwriting.ipynb
   ```

## 📚 Notebook Structure

### Cell 1: Environment Setup and Sample Data Upload
- Sets up S3 bucket with organized sample data
- Uploads realistic loan underwriting data from multiple sources
- **Note**: In production, this data comes from various systems (loan DB, BDA, CDR APIs, credit bureaus)

### Cell 2: Explore Sample Data Sources
- Demonstrates the structure of different data sources
- Shows how each source simulates a different production system:
  - **Loan Origination Database**: Application details and borrower information
  - **Document Processing System**: BDA processed payslips and documents
  - **CDR/Banking APIs**: Bank account and transaction data
  - **Credit Bureau APIs**: Credit reports and scores

### Cell 3: Income Assessment Agent
- Creates specialized agent for income analysis using `@tool` decorator
- Focuses on income stability, employment consistency, and debt-to-income ratios
- Tests agent with filtered sample data

### Cell 4: Expense Assessment Agent
- Creates specialized agent for expense pattern analysis
- Analyzes spending patterns, financial discipline, and expense sustainability
- Categorizes transactions and identifies risk flags

### Cell 5: Credit Assessment Agent
- Creates specialized agent for credit risk evaluation
- Evaluates credit scores, payment histories, and credit utilization
- Identifies potential red flags and creditworthiness indicators

### Cell 6: Supervisor Agent and Full Workflow
- Creates supervisor agent with all assessment agents as tools
- Includes multiple data retrieval tools simulating production systems
- Executes complete loan underwriting workflow
- Synthesizes findings into final loan decision

### Cell 7: Results Analysis and Production Considerations
- Analyzes comprehensive results from all agents
- Discusses production deployment patterns
- Provides guidance on scalability, security, and monitoring

## 🔧 Key Components

### Utility Modules

#### `s3_operations.py`
- **Purpose**: Handles S3 operations and simulates different production data sources
- **Key Functions**:
  - `setup_workshop_s3_bucket()`: Creates S3 bucket for workshop
  - `get_application_details()`: Simulates loan origination database
  - `get_document_from_s3()`: Retrieves BDA processed documents
  - `get_bank_account_details()`: Simulates CDR/Banking APIs
  - `get_credit_report()`: Simulates credit bureau APIs

#### `data_processing.py`
- **Purpose**: Filters and formats data for different assessment agents
- **Key Functions**:
  - `filter_data_for_income_agent()`: Prepares income-related data
  - `filter_data_for_expense_agent()`: Prepares expense transaction data
  - `filter_data_for_credit_agent()`: Prepares credit report data
  - `parse_agent_response()`: Structures agent responses

#### `sample_data.py`
- **Purpose**: Generates realistic sample data matching production formats
- **Key Functions**:
  - `get_application_details()`: Loan application data
  - `get_payslip_bda_result()`: BDA processed payslip
  - `get_bank_statement_bda_result()`: Bank transaction data
  - `get_credit_report_data()`: Credit bureau report

### Sample Data

The workshop includes realistic sample data that matches actual production formats:

- **Application Data**: Complete loan application with borrower details
- **BDA Results**: Processed payslip data in actual BDA output format
- **Bank Data**: Transaction history with categorized expenses
- **Credit Reports**: Comprehensive credit bureau data with scores and history

## 🎓 Educational Features

### Agents-as-Tools Pattern
- Each specialist agent is implemented as a `@tool` decorated function
- Supervisor agent uses specialist agents as tools for orchestration
- Demonstrates clean separation of concerns and reusability

### Production Simulation
- Data retrieval tools simulate real production systems
- Educational comments explain how each tool maps to production APIs
- No mocking or simulation - uses real AWS services (S3, Bedrock, Strands)

### Real-World Application
- Based on actual loan underwriting processes
- Uses realistic data formats and business logic
- Demonstrates production-ready patterns and error handling

## 🏭 Production Deployment Considerations

### Architecture Patterns
- **Microservices**: Deploy each agent as separate Lambda functions
- **API Gateway**: External integrations and request routing
- **Circuit Breakers**: Resilience and fault tolerance

### Data Integration
- **Loan DB**: Direct database connections or REST APIs
- **BDA**: AWS Bedrock Data Automation service calls
- **Banking**: Consumer Data Right (CDR) API integrations
- **Credit**: Direct credit bureau API connections

### Scalability & Performance
- **Async Processing**: SQS for loan application queues
- **Caching**: Frequently accessed data and model responses
- **Parallel Execution**: Concurrent assessment agent execution

### Security & Compliance
- **Encryption**: Data in transit and at rest
- **IAM**: Proper roles and policies
- **Audit Logging**: All loan decisions and data access
- **PII Handling**: Data retention and privacy policies

## ⏱️ Workshop Timeline

- **Total Duration**: 45-60 minutes
- **Cell 1-2**: 10 minutes (Setup and data exploration)
- **Cell 3-5**: 20 minutes (Individual agent creation and testing)
- **Cell 6**: 15 minutes (Supervisor agent and full workflow)
- **Cell 7**: 10 minutes (Results analysis and production discussion)

## 🧹 Cleanup

After completing the workshop, you can clean up AWS resources:

```python
from utils.s3_operations import cleanup_workshop_resources
cleanup_workshop_resources('your-bucket-name')
```

## 🔄 Next Steps

### Immediate Enhancements
1. Replace S3 simulation with real system integrations
2. Implement comprehensive error handling and retry logic
3. Add monitoring and alerting
4. Set up CI/CD pipeline for agent deployments

### Advanced Features
1. Add fraud detection and property valuation agents
2. Implement real-time decision APIs
3. Create loan officer dashboard
4. Add machine learning for risk scoring

## 📖 Additional Resources

- [AWS Strands Agents SDK Documentation](https://docs.aws.amazon.com/strands/)
- [AWS Bedrock Data Automation](https://docs.aws.amazon.com/bedrock/latest/userguide/data-automation.html)
- [Multi-Agent System Design Patterns](https://aws.amazon.com/blogs/machine-learning/)

## 🤝 Support

For questions or issues with this workshop:
1. Check the troubleshooting section in the notebook
2. Review the error handling in utility modules
3. Consult AWS Strands documentation
4. Contact workshop facilitators

---

**🎉 Ready to build production-ready multi-agent loan underwriting systems with AWS Strands!**