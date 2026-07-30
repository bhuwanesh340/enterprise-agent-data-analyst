FROM python:3.12-slim
WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

COPY pyproject.toml ./pyproject.toml
COPY app ./app
COPY README.md ./README.md

RUN pip install --no-cache-dir -e . && \
	pip install --no-cache-dir uvicorn[standard] && \
	addgroup --system appgroup && adduser --system --ingroup appgroup appuser && \
	chown -R appuser:appgroup /app

USER appuser

EXPOSE 8000
CMD ["python", "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
