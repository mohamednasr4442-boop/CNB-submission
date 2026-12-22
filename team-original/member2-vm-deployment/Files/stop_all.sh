#!/bin/bash
# Stop Nginx, Gunicorn and MySQL (used before a cold-start measurement).
cd /opt/course-notice-board
service nginx stop > /dev/null
[ -f gunicorn.pid ] && kill "$(cat gunicorn.pid)" 2>/dev/null
service mysql stop > /dev/null
echo "All services stopped"
