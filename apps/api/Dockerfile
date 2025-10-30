FROM python:3.11-slim
WORKDIR /app
COPY apps/api/requirements.txt requirements.txt
RUN pip install --no-cache-dir -r requirements.txt
COPY config ./config
COPY apps/api ./apps/api
ENV PYTHONPATH=/app
EXPOSE 8000
CMD ["uvicorn", "apps.api.main:app", "--host", "0.0.0.0", "--port", "8000"]

