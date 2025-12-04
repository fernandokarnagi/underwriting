import boto3

# Create the client
client = boto3.client('bedrock-agentcore-control', region_name="us-east-1")

# Call the CreateAgentRuntime operation
response = client.create_agent_runtime(
    agentRuntimeName='hellostrands2',
    agentRuntimeArtifact={
        'containerConfiguration': {
            # Your ECR image Uri
            'containerUri': '471774948982.dkr.ecr.us-east-1.amazonaws.com/agentcoretesting:latest'
        }
    },
    networkConfiguration={"networkMode":"PUBLIC"},
    # Your AgentCore Runtime role arn
    roleArn='arn:aws:iam::471774948982:role/AmazonBedrockAgentCoreSDKRuntime-us-east-1-c1381a51af'
)

print(response)