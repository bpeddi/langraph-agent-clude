import aws_cdk as cdk
from aws_cdk import (
    Stack,
    aws_iam as iam,
    aws_logs as logs,
    aws_secretsmanager as secretsmanager,
)
from constructs import Construct


class TradingAgentStack(Stack):
    def __init__(self, scope: Construct, construct_id: str, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        log_group = logs.LogGroup(
            self,
            "AgentLogs",
            log_group_name="/aws/agentcore/trading-agent",
            retention=logs.RetentionDays.ONE_MONTH,
            removal_policy=cdk.RemovalPolicy.DESTROY,
        )

        secret = secretsmanager.Secret(
            self,
            "AgentSecrets",
            secret_name="trading-agent/secrets",
            description="API keys for the AI Trading Agent",
            generate_secret_string=secretsmanager.SecretStringGenerator(
                secret_string_template='{"ALPACA_API_KEY":"","ALPACA_SECRET_KEY":"","SEARCH_API_KEY":"","ANTHROPIC_API_KEY":""}',
                generate_string_key="placeholder",
            ),
        )

        execution_role = iam.Role(
            self,
            "AgentExecutionRole",
            assumed_by=iam.ServicePrincipal("bedrock.amazonaws.com"),
            description="Execution role for AI Trading Agent on AgentCore",
        )

        execution_role.add_to_policy(
            iam.PolicyStatement(
                actions=["logs:CreateLogStream", "logs:PutLogEvents"],
                resources=[log_group.log_group_arn],
            )
        )

        secret.grant_read(execution_role)

        cdk.CfnOutput(self, "ExecutionRoleArn", value=execution_role.role_arn)
        cdk.CfnOutput(self, "SecretArn", value=secret.secret_arn)
        cdk.CfnOutput(self, "LogGroupName", value=log_group.log_group_name)
