# Course Notice Board - Stage 2 (Docker), Member 3
FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Dependencies first, so code changes do not trigger a reinstall
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Only the shared application files
COPY app.py .
COPY templates/ templates/
COPY static/ static/

# Do not run the web app as root (Gunicorn needs a home folder for its control socket)
RUN useradd --create-home --shell /usr/sbin/nologin appuser
USER appuser

EXPOSE 5000

CMD ["gunicorn", "--workers", "2", "--bind", "0.0.0.0:5000", "app:app"]
