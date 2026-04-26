import aws_cdk as cdk
from stacks.foundation_stack import FoundationStack
from stacks.runtime_stack import AgentRuntimeStack

app = cdk.App()

env = cdk.Environment(account="594801937661", region="us-east-1")

foundation = FoundationStack(app, "TradingAgentFoundation", env=env)

# Deploy AgentRuntimeStack only after the Docker image is pushed to ECR.
# Comment this out on first deploy, then uncomment after: docker push <ECR_URI>:latest
runtime = AgentRuntimeStack(app, "TradingAgentRuntime", foundation=foundation, env=env)

app.synth()
