# Course Notice Board - how to run

Run every command from the `code` folder. Database for members 1, 2 and 5 is MariaDB on the host, loaded from `database.sql`:

    sudo service mariadb start
    sudo mariadb < database.sql     # first time only
    sudo mariadb -e "CREATE USER IF NOT EXISTS 'noticeuser'@'%' IDENTIFIED BY 'Notice123'; GRANT ALL ON notice_board.* TO 'noticeuser'@'%';"
    python3 -m venv .venv && .venv/bin/pip install -r requirements.txt

## Member 1 - Flask (port 5002)
    DB_USER=noticeuser DB_PASSWORD=Notice123 PORT=5002 .venv/bin/python app.py

## Member 2 - Nginx + Gunicorn (port 80)
    sudo apt install -y nginx
    DB_USER=noticeuser DB_PASSWORD=Notice123 .venv/bin/gunicorn --workers 2 --bind 127.0.0.1:5000 --daemon app:app
    echo 'server { listen 80; server_name _; location / { proxy_pass http://127.0.0.1:5000; proxy_set_header Host $host; } }' | sudo tee /etc/nginx/conf.d/noticeboard.conf
    sudo rm -f /etc/nginx/sites-enabled/default
    sudo service nginx restart

## Member 3 - Docker Compose (port 5001)
    sudo docker compose up --build -d

## Member 4 - Kubernetes / Minikube (port 30080)
    minikube start --driver=docker
    minikube image build -t course-notice-board-web:latest .
    minikube kubectl -- create configmap mysql-initdb --from-file=database.sql
    minikube kubectl -- apply -f k8s/app.yaml
Open http://<minikube ip>:30080

## Member 5 - Hybrid (port 30081)
MariaDB must accept connections from the cluster:

    printf '[mariadbd]\nbind-address=0.0.0.0\n' | sudo tee /etc/mysql/mariadb.conf.d/99-cnb.cnf
    sudo systemctl restart mariadb

Set DB_HOST in `k8s/hybrid.yaml` to the host's own IP, then:

    minikube image build -t course-notice-board-hybrid:v1 .
    minikube kubectl -- create secret generic hybrid-db-secret --from-literal=DB_USER=noticeuser --from-literal=DB_PASSWORD=Notice123
    minikube kubectl -- apply -f k8s/hybrid.yaml
Open http://<minikube ip>:30081

The passwords here are for a local demo only.

## Folders
- `code/` - the files actually run on the Kali VM (screenshots and Member 5 measurements come from these).
- `team-original/` - the team files as handed in by the members. The only change: the blank fields in the Member 4 report were filled from his own log.
