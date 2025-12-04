# Strands-Agent WebSocket Integration Guide

This guide explains how to integrate with the Strands-Agent WebSocket API to build interactive real-time applications.

## Connection Basics

The Strands-Agent system uses WebSockets to provide real-time bidirectional communication between clients and the agent system. 

### Connection URL Structure

```
wss://{api-gateway-domain}/{stage}
```

Where:
- `api-gateway-domain` is the API Gateway domain name
- `stage` is the deployment stage (e.g., `prod`, `dev`, etc.)

### Query String Parameters

#### Region
**Syntax:** `?region=REGION_CODE`

**Valid values:**
- `US` - United States region (default if not specified)
- `APAC` - Asia Pacific region
- `EU` - Europe region

#### Model
**Syntax:** `?model=MODEL_TYPE`

**Valid values:**
- `Sonnet-3.7` - Claude 3.7 Sonnet model (default if not specified)
- `Sonnet-4` - Claude Sonnet 4 model

#### Deployed Endpoints
057952715296 - antonbax+enterprisefsi:
- `wss://z8qw1y5y9b.execute-api.us-west-2.amazonaws.com/prod` 


## Client-to-Server Messages

When sending messages to the Strands-Agent WebSocket API, clients use a simple message format:

### Schema

```json
{
  "prompt": "string"
}
```

Where:
- `prompt`: The user's request or query text

### Example

```json
{
  "prompt": "Analyze my income from the bank statements I've uploaded"
}
```

The WebSocket API automatically captures connection details (domain and stage) from the connection context, so clients don't need to include this information in their messages.

### Message Transformation Flow

Behind the scenes, your message undergoes these transformations:

1. **Client → API Gateway**: You send a simple JSON message with just the prompt
2. **API Gateway → WebSocket Handler**: API Gateway wraps your message with connection details
3. **WebSocket Handler → Strands-Agent Lambda**: The handler adds more context before passing to the agent

This simplified format makes integration easier while maintaining all the necessary context for processing requests.

## Server-to-Client Message Schema

The following JSON Schema defines the structure of messages sent from the server to clients:

```json
{
  "$schema": "http://json-schema.org/draft-07/schema#",
  "type": "object",
  "description": "Schema for messages sent through the Strands WebSocket API",
  "required": ["event_type", "event_details"],
  "properties": {
    "event_type": {
      "type": "string",
      "enum": ["SYSTEM", "AGENT", "JSON"],
      "description": "Indicates the category of the message (system, agent, or structured JSON data)"
    },
    "event_details": {
      "type": "object",
      "description": "Contains the details of the event"
    }
  },
  "allOf": [
    {
      "if": {
        "properties": {
          "event_type": { "const": "SYSTEM" }
        }
      },
      "then": {
        "properties": {
          "event_details": {
            "required": ["status"],
            "properties": {
              "status": {
                "type": "string",
                "description": "Indicates the type of system message"
              }
            },
            "oneOf": [
              {
                "properties": {
                  "status": { "const": "RECEIVED" }
                }
              },
              {
                "properties": {
                  "status": { "const": "ERROR" },
                  "data": {
                    "type": "string",
                    "description": "Error message"
                  }
                },
                "required": ["status", "data"]
              }
            ]
          }
        }
      }
    },
    {
      "if": {
        "properties": {
          "event_type": { "const": "AGENT" }
        }
      },
      "then": {
        "properties": {
          "event_details": {
            "required": ["status", "agent_name"],
            "properties": {
              "agent_name": {
                "type": "string",
                "description": "Name of the agent sending the message"
              },
              "status": {
                "type": "string",
                "description": "Indicates the type of agent message"
              }
            },
            "oneOf": [
              {
                "properties": {
                  "status": { "const": "THINKING" }
                }
              },
              {
                "properties": {
                  "status": { "const": "STREAMING" },
                  "data": {
                    "type": "string",
                    "description": "Content being streamed from the agent"
                  }
                },
                "required": ["status", "data"]
              },
              {
                "properties": {
                  "status": { "const": "REASONING" },
                  "data": {
                    "type": "string",
                    "description": "Reasoning text from the agent"
                  }
                },
                "required": ["status", "data"]
              },
              {
                "properties": {
                  "status": { "const": "TOOL_USE" },
                  "tool": {
                    "type": "string",
                    "description": "Name of the tool being used"
                  },
                  "input": {
                    "type": "object",
                    "description": "Tool-specific input parameters"
                  }
                },
                "required": ["status", "tool"]
              },
              {
                "properties": {
                  "status": { "const": "ERROR" },
                  "data": {
                    "type": "string",
                    "description": "Error message"
                  }
                },
                "required": ["status", "data"]
              },
              {
                "properties": {
                  "status": { "const": "COMPLETED" }
                }
              }
            ]
          }
        }
      }
    },
    {
      "if": {
        "properties": {
          "event_type": { "const": "JSON" }
        }
      },
      "then": {
        "properties": {
          "event_details": {
            "required": ["type", "data"],
            "properties": {
              "type": {
                "type": "string",
                "description": "Indicates the type of JSON data (e.g., 'income-analysis')"
              },
              "data": {
                "type": "object",
                "description": "Structured data payload"
              }
            }
          }
        }
      }
    }
  ]
}
```

This schema defines system, agent, and JSON messages, ensuring that each message follows a consistent structure with event_type and event_details fields.

## Server-to-Client Messages

The server responds with various message types, all following a consistent JSON structure with a `status` field indicating the message type. These messages are divided into system messages and agent messages.

## Message Types

The server sends two categories of messages: System and Agent messages. Each message follows the schema defined above, with different content in the event_details field.

## System Messages

System messages are general notifications from the WebSocket service itself, not specific to any agent.

### 1. RECEIVED

Sent immediately after receiving a client message to acknowledge receipt.

#### Example

```json
{
  "event_type": "SYSTEM",
  "event_details": {
    "status": "RECEIVED"
  }
}
```

### 2. ERROR (System-level)

Sent when a system-level error occurs. System-level errors don't include an agent_name.

#### Example

```json
{
  "event_type": "SYSTEM",
  "event_details": {
    "status": "ERROR",
    "data": "Invalid message format"
  }
}
```

## Agent Messages

Agent messages are sent by specific agents within the Strands system. They always include an `agent_name` field in the event_details object to identify which agent sent the message.

### 1. THINKING

Indicates the agent has started processing the request.

#### Example

```json
{
  "event_type": "AGENT",
  "event_details": {
    "status": "THINKING",
    "agent_name": "Supervisor"
  }
}
```

### 2. STREAMING

Contains generated content from the agent.

#### Example

```json
{
  "event_type": "AGENT",
  "event_details": {
    "status": "STREAMING",
    "agent_name": "Income Assessment",
    "data": "Based on the bank statements provided, your monthly income appears to be $5,250. This consists of a base salary of $4,800 and dividends averaging $450 per month."
  }
}
```

### 3. REASONING

Provides the agent's reasoning or thought process.

#### Example

```json
{
  "event_type": "AGENT",
  "event_details": {
    "status": "REASONING",
    "agent_name": "Income Assessment",
    "data": "I need to analyze the provided bank statements to identify recurring deposits that could indicate regular income. I'll look for patterns in transaction descriptions and amounts that suggest salary payments or other regular income sources."
  }
}
```

### 4. TOOL_USE

Notifies when an agent is using a tool.

#### Example

```json
{
  "event_type": "AGENT",
  "event_details": {
    "status": "TOOL_USE",
    "agent_name": "Income Assessment",
    "tool": "fetch_document",
    "input": {
      "document_id": "bank-statement-2023-04",
      "format": "pdf"
    }
  }
}
```

Note that the `input` field is optional and might not be sent if the tool doesn't require input parameters.

### 5. ERROR (Agent-level)

Sent when an error occurs in an agent's processing.

#### Example

```json
{
  "event_type": "AGENT",
  "event_details": {
    "status": "ERROR",
    "agent_name": "Income Assessment",
    "data": "Unable to process document: The provided bank statement is in an unsupported format"
  }
}
```

### 6. COMPLETED

Indicates that the agent has completed processing a request.

#### Example

```json
{
  "event_type": "AGENT",
  "event_details": {
    "status": "COMPLETED",
    "agent_name": "Supervisor"
  }
}
```

## JSON Messages

JSON messages contain structured data payloads with specific types. They are sent directly as a separate event type.

### Example

```json
{
  "event_type": "JSON",
  "event_details": {
    "type": "income-analysis",
    "data": {
      "monthly_income": 5250,
      "income_sources": ["Salary", "Dividends"],
      "confidence": 0.95
    }
  }
}
```
