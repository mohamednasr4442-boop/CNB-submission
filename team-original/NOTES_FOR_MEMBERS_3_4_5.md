# Notes for Members 3, 4, 5 (shared app version)

- Same code for everyone: `app.py`, `templates/`, `static/`, `database.sql`, `requirements.txt`.
- `requirements.txt` was missing from the original handoff; it is added here (Flask, mysql-connector-python, gunicorn - pinned).
- Run command: `gunicorn --bind 0.0.0.0:5000 app:app` (or `python app.py`). The app listens on port 5000.
- No code edits needed: everything is read from environment variables.

| Variable | Docker Compose | Kubernetes | Hybrid |
| --- | --- | --- | --- |
| DB_HOST | `mysql` (service name) | `mysql` (Service name) | VM IP address |
| DB_PORT | 3306 | 3306 | 3306 |
| DB_USER / DB_PASSWORD | same user as MySQL container | from Secret | user created on the VM MySQL (allow remote host, e.g. `'user'@'%'`) |
| DB_NAME | notice_board | notice_board | notice_board |

- Database: `database.sql` creates `notice_board`, table `announcements`, and the 2 shared sample rows. In Docker/K8s mount it into `/docker-entrypoint-initdb.d/`. Use the SAME 2 sample rows in all setups.
- Health check URL for readiness/startup timing: `/health` (200 = ready, 503 = DB unreachable).
- Measurement method used by Member 2: startup = seconds from starting the deployment until `/health` returns 200; response = average of 10 `curl -w '%{time_total}'` requests to `/`.
- Do not copy `.venv/` or `.env` from Member 1's zip (Windows venv, will not work on Linux).
- On Kali Linux the `mysql-server` package may not exist: install `mariadb-server` instead (same `mysql` client commands and the same `database.sql` work). For Docker/Kubernetes use the `mysql:8.0` image.
