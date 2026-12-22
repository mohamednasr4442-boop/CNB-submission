#!/bin/bash
# Course Notice Board - start MySQL, Gunicorn and Nginx, then wait until /health answers 200.
# Usage: sudo ./start_all.sh
APP_DIR=/opt/course-notice-board
APP_USER=shytan

START=$(date +%s.%N)
service mysql start > /dev/null
cd "$APP_DIR"
runuser -u "$APP_USER" -- .venv/bin/gunicorn --workers 2 --bind 127.0.0.1:5000 --daemon --pid gunicorn.pid app:app
service nginx start > /dev/null
until [ "$(curl -s -o /dev/null -w '%{http_code}' http://localhost/health)" = "200" ]; do sleep 0.1; done
END=$(date +%s.%N)
awk -v s="$START" -v e="$END" 'BEGIN { printf "Application ready after %.2f seconds\n", e - s }'
