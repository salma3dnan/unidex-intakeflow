# UNidex x IntakeFlow — production image (run behind an HTTPS reverse proxy).
FROM python:3.13-slim AS app
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PYTHONPATH=/app/backend APP_ENV=production
WORKDIR /app
COPY backend/requirements.txt /app/backend/requirements.txt
RUN pip install --no-cache-dir -r /app/backend/requirements.txt \
 && useradd --system --uid 10001 --home-dir /app --shell /usr/sbin/nologin unidex
COPY --chown=unidex:unidex backend /app/backend
COPY --chown=unidex:unidex frontend /app/frontend
COPY --chown=unidex:unidex alembic.ini /app/alembic.ini
COPY --chown=unidex:unidex migrations /app/migrations
COPY --chown=unidex:unidex data/research /app/data/research
COPY --chown=unidex:unidex scripts/retention.py scripts/bootstrap_admin.py /app/scripts/
USER unidex
EXPOSE 8000
HEALTHCHECK --interval=30s --timeout=5s --start-period=20s --retries=3 \
  CMD python -c "import urllib.request,sys;sys.exit(0 if urllib.request.urlopen('http://127.0.0.1:8000/api/ready',timeout=4).status==200 else 1)"
# Migrations run explicitly (never on an unknown schema); then the app starts.
CMD ["sh", "-c", "alembic upgrade head && exec uvicorn intakeflow.main:app --app-dir backend --host 0.0.0.0 --port 8000 --proxy-headers --forwarded-allow-ips='*'"]
