FROM python:3.12-slim AS test
WORKDIR /app
RUN pip install --no-cache-dir pytest==8.3.4
COPY reportclock.py ./
COPY tests ./tests
ENV PYTHONPATH=/app
RUN pytest -q
FROM python:3.12-slim
WORKDIR /app
RUN useradd --system --uid 10001 app
COPY --from=test /app/reportclock.py ./reportclock.py
USER 10001
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
ENTRYPOINT ["python", "reportclock.py"]
