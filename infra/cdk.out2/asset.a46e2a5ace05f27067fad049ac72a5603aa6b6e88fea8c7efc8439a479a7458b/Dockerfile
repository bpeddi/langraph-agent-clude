FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY agent/ ./agent/

ENV PYTHONUNBUFFERED=1
ENV LOG_LEVEL=INFO

ENTRYPOINT ["python", "-m", "agent.graph"]
