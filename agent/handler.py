"""
AWS Lambda entry point for the AI Trading Agent.

Lambda event schema:
    { "query": "Analyze NVDA options strategies" }

Response schema:
    { "statusCode": 200, "body": "<markdown answer>" }
"""
import json
import logging
import os

import boto3
from dotenv import load_dotenv

load_dotenv()

logger = logging.getLogger()
logger.setLevel(os.getenv("LOG_LEVEL", "INFO"))


def _load_secrets() -> None:
    """Pull API keys from Secrets Manager and inject into os.environ."""
    secret_name = os.getenv("SECRET_NAME")
    if not secret_name:
        return
    client = boto3.client("secretsmanager", region_name=os.getenv("AWS_REGION", "us-east-1"))
    response = client.get_secret_value(SecretId=secret_name)
    secrets = json.loads(response["SecretString"])
    for key, value in secrets.items():
        if key != "placeholder":
            os.environ.setdefault(key, value)


_load_secrets()

from agent.graph import run  # noqa: E402 — import after secrets are loaded


def handler(event: dict, context) -> dict:
    logger.info("handler invoked event=%s", json.dumps(event))
    query = event.get("query", "")
    if not query:
        return {"statusCode": 400, "body": "Missing 'query' field in request body"}

    try:
        answer = run(query)
        return {"statusCode": 200, "body": answer}
    except Exception as exc:
        logger.exception("handler error")
        return {"statusCode": 500, "body": f"Agent error: {exc}"}
