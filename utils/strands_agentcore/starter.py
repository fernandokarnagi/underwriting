from bedrock_agentcore_starter_toolkit import Runtime

agentcore_runtime = Runtime()

response = agentcore_runtime.configure(
    entrypoint="index.py",
    execution_role="arn:aws:iam::471774948982:role/AmazonBedrockAgentCoreSDKRuntime-us-east-1-c1381a51af",
    auto_create_ecr=True,
    requirements_file="requirements.txt"
)
print(response)

launch_result = agentcore_runtime.launch()
