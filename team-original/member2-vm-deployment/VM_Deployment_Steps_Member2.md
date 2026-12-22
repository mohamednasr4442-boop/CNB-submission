# VM Deployment - Member 2 (Ziad Ahmed Hassan)
Course Notice Board - CET 322. Stack on the VM: MySQL + Flask (Gunicorn) + Nginx reverse proxy.
VM: host `kali`, user `shytan`, app folder `/opt/course-notice-board`.

**Same app as Member 1 - nothing changed:** `app.py`, `templates/`, `static/`, `database.sql` are Member 1's files as they are. Database settings are Member 1's `.env.example` values (DB_USER=root, DB_PASSWORD=admin123, DB_NAME=notice_board). Only `requirements.txt` was added (it was missing in the handoff) and is shared with all members.

## Steps (screenshot number in brackets)
1. VM info: `hostname`, `whoami`, `ip -br addr` [01]
2. Install: `sudo apt update`, then `sudo apt install -y python3 python3-venv python3-pip nginx mysql-server` [02, 03]
3. Start MySQL: `sudo service mysql start` [04]
4. Set the root password from `.env.example` and import Member 1's schema:
   `sudo mysql -e "ALTER USER 'root'@'localhost' IDENTIFIED WITH mysql_native_password BY 'admin123'; FLUSH PRIVILEGES;"`
   `mysql -u root -p'admin123' -h 127.0.0.1 < database.sql` [05, 06]
5. App folder `/opt/course-notice-board`: `cp .env.example .env` [07]
6. Virtualenv + dependencies: `python3 -m venv .venv`, `.venv/bin/pip install -r requirements.txt` [08]
7. Run with Gunicorn on 127.0.0.1:5000 [09]
8. Nginx reverse proxy on port 80 (`Files/noticeboard.nginx.conf`), `sudo nginx -t` [10]
9. Check ports and /health [11]
10. Browser tests: list, add announcement (by Ziad Ahmed Hassan), details, About page (DB Connected), /health [15-20]
11. DB check after add [21]; full restart, data still there [22]
12. Measurements [12, 13, 14]

## Measurements (same method for every deployment)
- Deployment status: Works
- Startup time (stop everything, then start MySQL + Gunicorn + Nginx until `/health` = 200): 1.35 s, 1.33 s, 1.31 s (average 1.33 s)
- Page response time (10 x `curl` of `/` with the 2 shared sample announcements): first request 0.075 s, average 0.042 s
- Notes: only extra step compared with the others is installing/configuring Nginx and MySQL by hand; `requirements.txt` was missing in the original handoff.
- Caveat: these numbers were measured in the environment I used. If the instructor wants your VM's numbers, run `Files/start_all.sh` and the curl loop on your VM.

## Short paragraph for the report
On the virtual machine, the three components run as separate processes: MySQL stores the announcements, Gunicorn runs the Flask application, and Nginx receives requests on port 80 and forwards them to Gunicorn. The VM needed the most manual setup of the four methods (installing packages, importing the database, creating a virtualenv, configuring Nginx), but once running it was simple and fast to start, and the data stayed in MySQL after a full restart.

## Note about Kali
If `mysql-server` is not available on Kali, install `mariadb-server`; the same commands and `database.sql` work.
