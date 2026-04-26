import aws_cdk as cdk
from aws_cdk import (
    Stack,
    aws_lambda as lambda_,
    aws_logs as logs,
)
from constructs import Construct
from stacks.foundation_stack import FoundationStack


class AgentRuntimeStack(Stack):
    """
    Deploys the agent Lambda container function.

    Prerequisites:
        1. FoundationStack must be deployed first.
        2. Docker image must be pushed to ECR before deploying this stack:
               docker build -t trading-agent .
               docker tag trading-agent:latest <ECR_URI>:latest
               docker push <ECR_URI>:latest
    """

    def __init__(
        self,
        scope: Construct,
        construct_id: str,
        foundation: FoundationStack,
        **kwargs,
    ) -> None:
        super().__init__(scope, construct_id, **kwargs)

        fn = lambda_.DockerImageFunction(
            self,
            "AgentFunction",
            function_name="trading-agent",
            code=lambda_.DockerImageCode.from_ecr(
                repository=foundation.ecr_repo,
                tag_or_digest="latest",
            ),
            role=foundation.lambda_role,
            timeout=cdk.Duration.minutes(10),
            memory_size=1024,
            environment={
                "SECRET_NAME": foundation.secret.secret_name,
                "LOG_LEVEL": "INFO",
            },
            log_group=foundation.log_group,
            tracing=lambda_.Tracing.ACTIVE,
        )

        # Public HTTPS endpoint — no auth for now; add IAM auth for production
        fn_url = fn.add_function_url(
            auth_type=lambda_.FunctionUrlAuthType.NONE,
            cors=lambda_.FunctionUrlCorsOptions(
                allowed_origins=["*"],
                allowed_methods=[lambda_.HttpMethod.POST],
            ),
        )

        cdk.CfnOutput(self, "AgentFunctionUrl", value=fn_url.url)
        cdk.CfnOutput(self, "AgentFunctionArn", value=fn.function_arn)
