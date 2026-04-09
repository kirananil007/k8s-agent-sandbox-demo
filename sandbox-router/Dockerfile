FROM python:3.13-slim

WORKDIR /app

COPY pyproject.toml .
COPY sandbox_router.py .
RUN pip install --no-cache-dir .

RUN chown -R 1000:1000 /app
USER 1000

EXPOSE 8080

CMD ["uvicorn", "sandbox_router:app", "--host", "0.0.0.0", "--port", "8080"]
