# Course Notice Board

CET 322 — Introduction to Cloud Computing (Track B: Education). Instructors publish course announcements and students read or search them.

Member 1 (**Mohamed Nasr**) owns this application and the MySQL schema. Members 2–5 deploy the exact same application code across the four project stages.

## Team & Work Division

| Member | Name | Responsibility | Stage |
| --- | --- | --- | --- |
| Member 1 | Mohamed Nasr | Application & Database | Flask App & MySQL Schema (`database.sql`) |
| Member 2 | Ziad Ahmed | VM Engineer | Stage 1 — Kali Linux VM, Nginx & MySQL |
| Member 3 | Ahmed Abdelaziz | Container Engineer | Stage 2 — Dockerfile, Network & Volume |
| Member 4 | Ahmed Mohamed | Kubernetes Engineer | Stage 3 — Minikube Deployment & Service |
| Member 5 | Amir Ramy | Hybrid & Comparison Lead | Stage 4 — Hybrid (K8s App + VM DB) & Measurements |

## Pages & Endpoints

| Page / Endpoint | URL | What it does |
| --- | --- | --- |
| Announcement board | `http://127.0.0.1:5000/` | Lists and searches (`?q=...`) all announcements |
| Create announcement | `http://127.0.0.1:5000/add` | Form that saves a new announcement to MySQL |
| Single announcement | `http://127.0.0.1:5000/announcement/1` | Shows full details with Edit and Delete actions |
| Edit announcement | `http://127.0.0.1:5000/announcement/1/edit` | Updates an existing announcement |
| Course & Team | `http://127.0.0.1:5000/about` | Course overview, live DB status, notice count, and team roles |
| Health check | `http://127.0.0.1:5000/health` | JSON health probe (`{"status": "ok"}` or `503`) |

## Requirements

- Python 3
- MySQL 8 (local install on Kali Linux/Windows, or the Docker container below)

## Database Setup

Create the `notice_board` database, `announcements` table, and sample rows once:

```bash
mysql -u root -p < database.sql
```

If running MySQL locally in Docker for development:

```powershell
docker run -d --name notice-board-db -e MYSQL_ROOT_PASSWORD=admin123 -e MYSQL_DATABASE=notice_board -p 3306:3306 mysql:8.0
Get-Content database.sql -Raw | docker exec -i notice-board-db mysql -uroot -padmin123
```

## Run Locally (Windows PowerShell)

```powershell
cd D:\Desktop\Course-Notice-Board
copy .env.example .env
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

Open `http://127.0.0.1:5000/` in your browser.

## Run on Kali Linux / Deployment Environments (Members 2–5)

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python3 app.py
```

### Environment Variables

All deployment settings are read from environment variables (or `.env`) so no code edits are needed in `app.py`:

| Variable | Default | Purpose |
| --- | --- | --- |
| `DB_HOST` | `127.0.0.1` | MySQL hostname or IP (e.g., `mysql` in Docker/K8s, or VM IP in Hybrid) |
| `DB_PORT` | `3306` | MySQL port |
| `DB_USER` | `root` | MySQL username |
| `DB_PASSWORD` | `admin123` | MySQL password (set via environment/Secrets in deployment) |
| `DB_NAME` | `notice_board` | Database name |
| `SECRET_KEY` | `course-notice-board-dev` | Flask session secret key |
| `PORT` | `5000` | HTTP port Flask listens on (`0.0.0.0:$PORT`) |
| `FLASK_DEBUG` | `false` | Set `true` only during local development |

## Handoff Package from Member 1

- `app.py` — Flask routes (`/`, `/add`, `/announcement/<id>`, `/announcement/<id>/edit`, `/announcement/<id>/delete`, `/about`, `/health`)
- `database.sql` — `notice_board.announcements` schema + shared sample announcements
- `requirements.txt` — Python dependencies (`Flask`, `mysql-connector-python`)
- `templates/` and `static/style.css` — UI templates and styling
- `.env.example` — environment template (do not commit `.env` or `.venv/`)
