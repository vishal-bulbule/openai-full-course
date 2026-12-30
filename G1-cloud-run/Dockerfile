FROM python:3.12-slim
ENV PYTHONUNBUFFERED=1 PORT=8080
WORKDIR /srv
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY app ./app
RUN useradd --create-home claims
USER claims
CMD exec uvicorn app.main:app --host 0.0.0.0 --port $PORT --timeout-graceful-shutdown 8 --no-access-log
