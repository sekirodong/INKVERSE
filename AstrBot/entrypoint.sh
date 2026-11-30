#!/bin/bash
set -e

# run migrations (only for web service, not worker)
if [ "$1" != "celery" ]; then
    flask --app run.py db upgrade || true
fi

# If no command provided, start gunicorn (web service)
if [ $# -eq 0 ]; then
    exec gunicorn --bind 0.0.0.0:5000 "run:app"
else
    # Execute the provided command (e.g., celery worker)
    exec "$@"
fi
