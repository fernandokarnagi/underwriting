import boto3
import json

client = boto3.client('bedrock-agentcore', region_name='us-east-1')
payload = json.dumps({"websocket": {"connectionId": "abc123def456","domainName": "example.execute-api.us-west-2.amazonaws.com","stage": "prod","region": "US","model": "us.anthropic.claude-3-7-sonnet-20250219-v1:0","message": {"prompt": "{\"application_id\": \"14b1bb3b-f411-44d4-897c-0beabecf2664\"}"}}})

response = client.invoke_agent_runtime(
    agentRuntimeArn='arn:aws:bedrock-agentcore:us-east-1:471774948982:runtime/hellostrands-uCGQlUHP36',
    runtimeSessionId='dfmeoagmreaklgmrkleafremoigrmtesogmtrskhmtkrlshmt',  # Must be 33+ chars
    payload=payload,
    qualifier="DEFAULT" # Optional
)
response_body = response['response'].read()
response_data = json.loads(response_body)
print("Agent Response:", response_data)