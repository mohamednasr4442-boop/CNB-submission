# Kubernetes Deployment - Member 4 (Ahmed Mohamed)
Course Notice Board, CET 322. Stage 3: running the app on Minikube.

I used the same app, `database.sql`, Dockerfile and sample data as the other members. Nothing in the code was changed.

## Files
| File | What it does |
| --- | --- |
| `k8s/00-secret.yaml` | DB user, password and secret key |
| `k8s/01-mysql-initdb-configmap.yaml` | `database.sql`, so MySQL creates the table on first start |
| `k8s/02-mysql.yaml` | MySQL deployment, volume claim and a service called `mysql` |
| `k8s/03-web.yaml` | Flask deployment and a NodePort service on port 30080 |
| `measure.sh` | Startup time and response time, same method as Members 2 and 3 |

## How it works
```
Browser -> NodePort 30080 -> web service -> web pod (Flask + Gunicorn)
                                                |  DB_HOST=mysql
                                                v
                              mysql service -> mysql pod -> mysql-pvc
```
The app reaches the database by the service name `mysql`. MySQL is only reachable inside the cluster.

## Steps (from the project root)
1. `minikube start`
2. `minikube image build -t course-notice-board-web:latest .`
3. `kubectl apply -f member4-kubernetes-deployment/k8s/`
4. `kubectl get pods -w` (wait until both are Ready)
5. `kubectl get pods,svc,pvc`
6. `minikube service web --url` and open the link

On macOS/Windows with the Docker driver, keep the `minikube service` terminal open and use the 127.0.0.1 address it prints.

## Tests
| Test | Result |
| --- | --- |
| `/`, `/add`, `/announcement/1`, `/about`, `/health` | `/health` returned 200 and `/` returned 200. The other pages are not recorded in the log |
| Home page shows the 2 sample announcements | See screenshot 05 |
| Add an announcement | Passed (announcement saved) |
| `kubectl delete pod -l app=web`, data still there | Passed |
| `kubectl delete pod -l app=mysql`, data still there | Passed |

Note: `kubectl delete -f k8s/` also deletes the volume claim, so the data goes back to the 2 sample announcements. To keep the data, use `kubectl delete deployment web mysql`.

## Measurements
Run `./member4-kubernetes-deployment/measure.sh` and then `./member4-kubernetes-deployment/measure.sh --fresh`. On macOS/Windows: `URL=http://127.0.0.1:PORT ./member4-kubernetes-deployment/measure.sh`.

- Startup: seconds from `kubectl apply` until `/health` returns 200, 3 runs.
- Response: average of 10 `curl` requests to `/`.

| Measure | Result |
| --- | --- |
| Deployment status | mysql and web both 1/1 Running |
| Startup time | 8.99, 12.95, 9.80, average 10.58 s |
| Page response time | average 0.0628 s |
| Notes | Empty volume start: average 11.45 s. Measured through the `minikube service` tunnel |

Test machine: Windows 11 Home, Docker driver, Minikube v1.39.0, Kubernetes v1.37.0

## Problems I may hit
- `ErrImageNeverPull`: the image is not inside Minikube. Build it again with step 2, then `kubectl rollout restart deployment web`.
- Web pod not Ready: MySQL is still starting. Check `kubectl logs deploy/mysql`.
- `database.sql` not imported: it only runs on an empty volume. Delete the deployments and `mysql-pvc`, then apply again.
- URL not opening on macOS/Windows: use `minikube service web --url` and keep the terminal open.

## Report paragraph
The app runs on Minikube as two deployments, web and mysql. The web pod reaches the database through the service name `mysql`. The settings come from a Secret, the database script from a ConfigMap, and the data is kept in the claim `mysql-pvc`. The web app is exposed with a NodePort on 30080. Average startup was 10.58 s with existing data and 11.45 s with an empty volume. The average home page response with existing data was 62.8 ms.

## Screenshots to take
1. `minikube status`
2. Image build
3. `kubectl apply` output
4. `kubectl get pods,svc,pvc`
5. Website: home page, add form, saved announcement, `/health`
6. Pod delete test and data still there
7. `measure.sh` output
