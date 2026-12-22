# Docker Deployment - Member 3 (Ahmed Abdelaziz)
Course Notice Board - CET 322, Stage 2 (Containers). Stack: Flask (Gunicorn) container + MySQL 8.0 container, run with Docker Compose.

**Same app as Members 1 and 2, nothing changed:** `app.py`, `templates/`, `static/`, `database.sql` and `requirements.txt` are used as they are, with the same database settings as `.env.example` and the same 2 sample announcements.

## Files
| File | Purpose |
| --- | --- |
| `Dockerfile` | Builds the web image: `python:3.11-slim`, dependencies, app files, Gunicorn with 2 workers (same as the VM), non-root user |
| `docker-compose.yml` | Runs `web` + `mysql` with the network, volume and healthcheck |
| `.dockerignore` | Keeps `.env`, docs, screenshots and other members' files out of the image |
| `member3-docker-deployment/measure.sh` | Repeats the measurements below |

## How it is connected
```
Browser -> localhost:5001 -> [web: Gunicorn + Flask, port 5000]
                                   | notice-net (bridge), DB_HOST=mysql
                                   v
                             [mysql: MySQL 8.0, port 3306] -> mysql_data (named volume)
```
MySQL is not published to the host; only the web container can reach it through `notice-net`.

## Commands (run from the project root, with Docker Desktop running)
| Task | Command |
| --- | --- |
| Build and start | `docker compose up --build -d` |
| Show containers and health | `docker compose ps` |
| Show logs | `docker compose logs` (one service: `docker compose logs web`) |
| Restart | `docker compose restart` |
| Stop, **keep** the data | `docker compose down` |
| Stop and **delete** the data | `docker compose down -v` |
| Use another host port | `WEB_PORT=8080 docker compose up -d` |

Open `http://localhost:5001/`. After `down -v`, the next `up` imports `database.sql` again, so the board returns to the 2 sample announcements.

## Measured results (for Member 5)
| Measure | Docker Compose result |
| --- | --- |
| Deployment status | Works |
| Startup time | 2.03 s, 2.08 s, 2.09 s (**average 2.07 s**) |
| Page response time | First request 0.0154 s, **average 0.0086 s** |
| Notes | First start with an empty database: 6.10 s, 6.08 s, 6.09 s (average 6.09 s). Host port 5001 is used because macOS occupies 5000. The app waits for MySQL through a healthcheck. Data is kept in a named volume. |

**Method (same as Member 2):**
- Startup: everything stopped, then seconds from `docker compose up -d` until `/health` returns 200, 3 runs. The main value uses an existing data volume, because the VM database was also already imported. Image download and build time are not included.
- Response: average of 10 `curl -w '%{time_total}'` requests to `/` with the 2 sample announcements.
- Test machine: Apple M4, macOS 26.5.2, Docker 29.6.1 (10 CPUs, about 8 GB RAM for Docker), MySQL 8.0.46.

**Caveat for the comparison:** the VM numbers (1.33 s startup, 0.042 s response) came from a different environment, and the VM also has Nginx in front of Gunicorn. The difference is therefore not caused by Docker alone.

## Tests done
| Test | Result |
| --- | --- |
| `/`, `/add`, `/announcement/1`, `/about`, `/health` | HTTP 200 |
| Add an announcement through `/add` | Saved as ID 3 and shown on the home page |
| `docker compose restart` | Announcement still there |
| `docker compose down`, then `docker compose up -d` | Announcement still there |
| Cleanup with `docker compose down -v`, then `up -d` | Back to the 2 sample announcements |

## Issues solved
1. **App starting before the database:** MySQL needs time to initialise. A healthcheck queries the `announcements` table, and `web` starts only when MySQL is healthy (`condition: service_healthy`). The check uses `127.0.0.1` (TCP) because MySQL's temporary first-run server does not accept TCP, so it cannot report ready too early.
2. **Data persistence:** containers are disposable, so MySQL data is stored in the named volume `mysql_data`.
3. **Port 5000 in use on macOS** (Control Center, normally the AirPlay Receiver): host port 5001 is mapped to container port 5000.
4. **Gunicorn control socket error** (`Permission denied: '/home/appuser'`): fixed by giving the non-root user a home folder.

The password in `docker-compose.yml` is the team's shared demo value. A real deployment would use secrets and a limited database user instead of root.

## Paragraph for the final report
In the Docker deployment, the application and the database run in two separate containers managed by Docker Compose. The web image is built from `python:3.11-slim` and runs the shared Flask application with Gunicorn, while the database uses the official MySQL 8.0 image and is created automatically from `database.sql` on the first start. Both containers share a custom bridge network, so the application reaches the database by its service name, `mysql`. A healthcheck delays the application until the database is ready, and a named volume keeps the announcements when the containers are removed and recreated. The whole stack starts with one command; it was ready in 2.07 seconds on average with an existing database and 6.09 seconds on a first start with an empty one, and the announcements page responded in 0.0086 seconds on average.

## Presentation script (about 1.5 minutes)
> Hello, I am Ahmed Abdelaziz, and I worked on Stage 2, the Docker deployment.
>
> I used exactly the same application and sample data as the VM stage. The difference is how we run it. On the VM, packages were installed and configured by hand. Here, the setup is written in two files: a Dockerfile and a Docker Compose file.
>
> We have two containers. The first runs our Flask application with Gunicorn. The second runs MySQL 8. They are on one private Docker network, so the application finds the database by its service name, "mysql". The database is not exposed outside Docker.
>
> *(Run `docker compose up -d`, then `docker compose ps`.)*
>
> With one command, everything starts. MySQL shows "healthy". This matters because the application must not start before the database is ready, so Compose waits for the healthcheck.
>
> *(Open `http://localhost:5001` and add an announcement.)*
>
> Now I add an announcement. Then I remove the containers with `docker compose down` and start them again.
>
> *(Run `docker compose down`, `docker compose up -d`, then refresh.)*
>
> The announcement is still here, because the data is in a named volume, not inside the container.
>
> In our measurements, startup took about 2.1 seconds on average, or 6.1 seconds the first time, when the database is created. The page response was about 9 milliseconds.
>
> To conclude, Docker made the deployment repeatable: the same files can run the same stack on another machine with Docker. Thank you.

## Screenshot checklist
Save them in `member3-docker-deployment/Screenshots/`. Run the commands from the project root, in this order.

- [ ] **01-docker-version**: `docker --version && docker compose version`
- [ ] **02-dockerfile**: `cat Dockerfile`
- [ ] **03-compose-file**: `cat docker-compose.yml`
- [ ] **04-clean-build**: `docker compose down -v`, then `docker compose up --build -d` (deletes this project's data and restores the samples)
- [ ] **05-containers-healthy**: `docker compose ps`
- [ ] **06-images**: `docker compose images`
- [ ] **07-network**: `docker network inspect course-notice-board_notice-net`
- [ ] **08-volume**: `docker volume inspect course-notice-board_mysql_data`
- [ ] **09-logs**: `docker compose logs --tail 20`
- [ ] **10-measurements**: `./member3-docker-deployment/measure.sh` (values will differ slightly; if you use this screenshot as evidence, put its numbers in the table, paragraph and script)
- [ ] **11-browser-home**: `http://localhost:5001/` with the 2 sample announcements
- [ ] **12-browser-add-form**: `http://localhost:5001/add` filled in, before submitting
- [ ] **13-browser-saved**: the announcement page after submitting
- [ ] **14-browser-home-after-add**: `http://localhost:5001/` with 3 announcements
- [ ] **15-browser-about**: `http://localhost:5001/about` with Database Status "Connected"
- [ ] **16-browser-health**: `http://localhost:5001/health`
- [ ] **17-db-after-add**: `docker compose exec mysql mysql -uroot -padmin123 -e "SELECT * FROM notice_board.announcements"`
- [ ] **18-persistence**: `docker compose down`, `docker compose up -d`, then refresh the home page: 3 announcements
- [ ] **19-docker-desktop**: Docker Desktop, Containers page, `course-notice-board` expanded

For Checkpoint 1, the most useful ones are 02, 03, 05, 11, 14 and 18.
When finished, run `docker compose down -v`, then `docker compose up -d` to return to the sample data.
