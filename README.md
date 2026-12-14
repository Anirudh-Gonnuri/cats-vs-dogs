# Cats vs Dogs on Kubernetes

Voting web app deployed to Kubernetes, with Helm, a CI/CD pipeline and Prometheus/Alertmanager/Grafana monitoring.
Image: [anirudh68/cats-vs-dogs](https://hub.docker.com/r/anirudh68/cats-vs-dogs)

| Path | What |
| --- | --- |
| `app/` | App (Python stdlib), Dockerfile, `test_app.py` |
| `k8s/` | Namespace, ConfigMap, Secret, Deployment (2 replicas, requests/limits), NodePort Service, Job, CronJob |
| `helm/cats-vs-dogs/` | Helm chart |
| `.github/workflows/ci-cd.yml` | Push to `main` → build → test → publish to Docker Hub → rolling deploy to Kubernetes |
| `monitoring/` | kube-prometheus-stack values, PrometheusRule, AlertmanagerConfig, Grafana dashboard |

## Run

```bash
kubectl apply -f k8s/                                   # app, config, secret, job, cronjob
kubectl -n catsdogs scale deploy/cats-vs-dogs --replicas=4
kubectl -n catsdogs set image deploy/cats-vs-dogs cats-vs-dogs=anirudh68/cats-vs-dogs:1.1.0
helm install catsdogs helm/cats-vs-dogs -n catsdogs-helm --create-namespace
helm upgrade catsdogs helm/cats-vs-dogs -n catsdogs-helm --set config.title="Cats vs Dogs (Helm upgrade)"
kubectl apply -f monitoring/alert-rules.yaml -f monitoring/alertmanager-config.yaml -f monitoring/grafana-dashboard-configmap.yaml
```

The pipeline runs on a self-hosted runner (label `catsdogs`) that has Docker Hub credentials and kubectl access,
so no registry or cluster secrets are stored in GitHub. The Secret YAML contains placeholders only.
