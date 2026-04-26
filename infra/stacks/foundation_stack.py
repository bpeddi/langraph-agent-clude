import aws_cdk as cdk
from aws_cdk import (
    Stack,
    aws_iam as iam,
    aws_logs as logs,
    aws_secretsmanager as secretsmanager,
    aws_ecr as ecr,
)
from constructs import Construct


class FoundationStack(Stack):
    def __init__(self, scope: Construct, construct_id: str, **kwargs) -> None:
        super().__init__(scope, construct_id, **kwargs)

        self.log_group = logs.LogGroup(
            self,
            "AgentLogs",
            log_group_name="/aws/agentcore/trading-agent",
            retention=logs.RetentionDays.ONE_MONTH,
            removal_policy=cdk.RemovalPolicy.DESTROY,
        )

        self.secret = secretsmanager.Secret(
            self,
            "AgentSecrets",
            secret_name="trading-agent/secrets",
            description="API keys for the AI Trading Agent",
            generate_secret_string=secretsmanager.SecretStringGenerator(
                secret_string_template=(
                    '{"ALPACA_API_KEY":"","ALPACA_SECRET_KEY":"",'
                    '"SEARCH_API_KEY":"","ANTHROPIC_API_KEY":"",'
                    '"ALPACA_BASE_URL":"https://data.alpaca.markets"}'
                ),
                generate_string_key="placeholder",
            ),
        )

        # ECR repository for the agent container image
        self.ecr_repo = ecr.Repository(
            self,
            "AgentRepo",
            repository_name="trading-agent",
            image_scan_on_push=True,
            removal_policy=cdk.RemovalPolicy.DESTROY,
            auto_delete_images=True,
            lifecycle_rules=[
                ecr.LifecycleRule(
                    description="Keep last 5 images",
                    max_image_count=5,
                    rule_priority=1,
                    tag_status=ecr.TagStatus.ANY,
                )
            ],
        )

        # IAM role assumed by the Lambda runtime
        self.lambda_role = iam.Role(
            self,
            "AgentLambdaRole",
            assumed_by=iam.ServicePrincipal("lambda.amazonaws.com"),
            description="Execution role for AI Trading Agent Lambda",
            managed_policies=[
                iam.ManagedPolicy.from_aws_managed_policy_name(
                    "service-role/AWSLambdaBasicExecutionRole"
                )
            ],
        )

        self.secret.grant_read(self.lambda_role)
        self.ecr_repo.grant_pull(self.lambda_role)

        cdk.CfnOutput(self, "EcrRepoUri", value=self.ecr_repo.repository_uri)
        cdk.CfnOutput(self, "LambdaRoleArn", value=self.lambda_role.role_arn)
        cdk.CfnOutput(self, "SecretArn", value=self.secret.secret_arn)
        cdk.CfnOutput(self, "LogGroupName", value=self.log_group.log_group_name)
