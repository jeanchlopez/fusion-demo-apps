# 🍦 Cream de la Crème

**Ice Cream Fleet & Shop Management Application** — built with Python/Flask, PostgreSQL, and designed for Red Hat OpenShift.

---

## What It Does

Cream de la Crème is a full-stack web application for managing a fleet of ice cream trucks and ice cream shops. It lets you:

- **Manage Locations** — Create, update, and delete ice cream trucks and shops, each with a custom sales tax rate.
- **Manage Products** — Add products to each location with pricing for small, medium, and large sizes. Mark products as available for trucks only, shops only, or both (via checkbox/radio controls).
- **Place Orders** — Select a location, pick products and quantities, see a live subtotal/tax/total breakdown, add a tip, and submit the order.
- **Track Orders** — View, filter, and manage order status (pending → completed → cancelled).

---

## Architecture

```
┌───────────────────────────────────────────────────────────┐
│                   Red Hat OpenShift Cluster                │
│                                                           │
│  ┌─────────────────────┐    ┌──────────────────────────┐  │
│  │  Frontend Pod        │    │  Database Pod             │  │
│  │  ┌────────────────┐  │    │  ┌─────────────────────┐  │  │
│  │  │ Python/Flask    │  │    │  │ PostgreSQL 15       │  │  │
│  │  │ + Gunicorn      │──┼────┼─▶│ (RHEL9 UBI Image)  │  │  │
│  │  │ Port 8080       │  │    │  │ Port 5432           │  │  │
│  │  └────────────────┘  │    │  └─────────────────────┘  │  │
│  └──────────┬──────────┘    └────────────┬─────────────┘  │
│             │                            │                 │
│     ┌───────▼───────┐           ┌────────▼──────────┐     │
│     │ OCP Service   │           │ OCP Service        │     │
│     │ (ClusterIP)   │           │ (ClusterIP:5432)   │     │
│     └───────┬───────┘           └────────┬──────────┘     │
│             │                            │                 │
│     ┌───────▼───────┐           ┌────────▼──────────┐     │
│     │ OCP Route     │           │ OCP Route          │     │
│     │ (HTTPS edge)  │           │ (passthrough)      │     │
│     └───────────────┘           └───────────────────┘     │
│                                                           │
│     ┌──────────────────────────────────────────────┐      │
│     │ PersistentVolumeClaim (customizable SC)       │      │
│     │ Mounted at /var/lib/pgsql/data                │      │
│     └──────────────────────────────────────────────┘      │
└───────────────────────────────────────────────────────────┘
```

**Key points:**
- Frontend and database run in **separate pods**.
- The database is accessible via a **ClusterIP Service** for inter-pod communication and via an **OpenShift Route** for external access.
- Database storage uses a **PersistentVolumeClaim** with a configurable `storageClass`.
- The frontend is exposed via an **OpenShift Route** with TLS edge termination.

---

## Tech Stack

| Component   | Technology                                  |
|-------------|---------------------------------------------|
| Language    | Python 3.11                                 |
| Web Framework | Flask + Gunicorn                          |
| ORM         | SQLAlchemy + Flask-Migrate                  |
| Database    | PostgreSQL 15 (RHEL9 UBI image)             |
| Frontend    | HTML + Jinja2 templates + vanilla JS        |
| Container   | UBI9 Python 3.11 base image                 |
| Orchestration | Red Hat OpenShift (Kubernetes)            |
| Deployment  | Helm 3 chart / ArgoCD GitOps               |

---

## Quick Start

### Prerequisites

- A Red Hat OpenShift cluster (4.x)
- `oc` CLI logged in to the cluster
- `helm` CLI installed (v3+)
- A container registry (Quay.io, Docker Hub, etc.)

### 1. Build & Push the Container Image

```bash
# From the repository root
podman build -t quay.io/YOUR_USER/cream-de-la-creme:latest .
podman push quay.io/YOUR_USER/cream-de-la-creme:latest
```

### 2. Deploy with Helm

```bash
# Create a project/namespace
oc new-project cream-de-la-creme

# Install the Helm chart
helm install cream ./helm-chart \
  --set frontend.image.repository=quay.io/YOUR_USER/cream-de-la-creme \
  --set frontend.image.tag=latest \
  --set frontend.secretKey="$(openssl rand -hex 32)" \
  --set database.password="$(openssl rand -hex 16)" \
  --set database.persistence.storageClass="gp3-csi"
```

### 3. Access the Application

```bash
# Get the frontend route URL
oc get route cream-frontend -o jsonpath='{.spec.host}'
```

Open the URL in your browser — that's it!

---

## Deploy via GitOps (ArgoCD)

If your OpenShift cluster has OpenShift GitOps (ArgoCD) installed:

1. Push this repository to your GitHub account.
2. Edit `gitops/argocd-application.yaml`:
   - Set `repoURL` to your GitHub repo URL.
   - Update image repository and credentials in `helm.values`.
3. Apply the ArgoCD Application:

```bash
oc apply -f gitops/argocd-application.yaml
```

ArgoCD will automatically sync and deploy the application. Any future `git push` to the `main` branch will trigger an automatic re-deploy.

---

## Configuration Reference

All configuration is done through `helm-chart/values.yaml`. Key parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `frontend.replicaCount` | Number of frontend pod replicas | `1` |
| `frontend.image.repository` | Frontend container image | `quay.io/CHANGEME/cream-de-la-creme` |
| `frontend.secretKey` | Flask secret key | `change-this-...` |
| `database.user` | PostgreSQL username | `creamuser` |
| `database.password` | PostgreSQL password | `creampass` |
| `database.name` | PostgreSQL database name | `creamdb` |
| `database.port` | PostgreSQL port | `5432` |
| `database.persistence.storageClass` | PVC storage class (empty = cluster default) | `""` |
| `database.persistence.size` | PVC size | `5Gi` |
| `route.frontend.enabled` | Create frontend OpenShift Route | `true` |
| `route.database.enabled` | Create database OpenShift Route | `true` |

---

## Project Structure

```
cream-de-la-creme/
├── app/                          # Python Flask application
│   ├── app.py                    # Main application (models, routes, logic)
│   ├── wsgi.py                   # Gunicorn WSGI entry point
│   ├── requirements.txt          # Python dependencies
│   └── templates/                # Jinja2 HTML templates
│       ├── base.html             # Base layout with full CSS design system
│       ├── index.html            # Dashboard
│       ├── locations/            # Location CRUD templates
│       ├── products/             # Product CRUD templates
│       └── orders/               # Order management templates
├── db/
│   └── init.sql                  # Database initialization script
├── helm-chart/                   # Helm 3 chart
│   ├── Chart.yaml
│   ├── values.yaml               # All configurable values
│   └── templates/
│       ├── _helpers.tpl           # Template helpers
│       ├── secret.yaml            # Shared credentials Secret
│       ├── pvc.yaml               # PersistentVolumeClaim
│       ├── db-deployment.yaml     # PostgreSQL Deployment
│       ├── db-service.yaml        # Database ClusterIP Service
│       ├── frontend-deployment.yaml # Flask Deployment
│       ├── frontend-service.yaml  # Frontend ClusterIP Service
│       └── routes.yaml            # OpenShift Routes (frontend + DB)
├── gitops/
│   └── argocd-application.yaml   # ArgoCD Application for GitOps deployment
├── Dockerfile                    # Multi-stage container build
├── .gitignore
└── README.md
```

---

## License

MIT
