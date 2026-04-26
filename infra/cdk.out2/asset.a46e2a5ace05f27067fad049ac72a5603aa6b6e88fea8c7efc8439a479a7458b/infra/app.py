import aws_cdk as cdk
from stacks.agent_stack import TradingAgentStack

app = cdk.App()

TradingAgentStack(
    app,
    "TradingAgentStack",
    env=cdk.Environment(
        account=app.node.try_get_context("account"),
        region=app.node.try_get_context("region") or "us-east-1",
    ),
)

app.synth()
