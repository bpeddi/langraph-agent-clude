FROM public.ecr.aws/lambda/python:3.11

WORKDIR ${LAMBDA_TASK_ROOT}

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY agent/ ./agent/

ENV PYTHONUNBUFFERED=1
ENV LOG_LEVEL=INFO

# Lambda handler — also supports CLI: python -m agent.graph --query "..."
CMD ["agent.handler.handler"]
