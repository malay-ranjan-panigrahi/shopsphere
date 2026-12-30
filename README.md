<div align="center">

# 🛍️ ShopSphere

### Cloud-Native E-Commerce Platform | DevOps • CI/CD • GitOps • Observability

A full-stack e-commerce application built with **React, FastAPI, and PostgreSQL**, supported by an end-to-end DevOps workflow using **Docker, Jenkins, Kubernetes, Helm, Argo CD, Terraform, Prometheus, and Grafana**.

<p>
  <img src="https://img.shields.io/badge/React-Frontend-61DAFB?style=for-the-badge&logo=react&logoColor=black" alt="React">
  <img src="https://img.shields.io/badge/FastAPI-Backend-009688?style=for-the-badge&logo=fastapi&logoColor=white" alt="FastAPI">
  <img src="https://img.shields.io/badge/PostgreSQL-Database-4169E1?style=for-the-badge&logo=postgresql&logoColor=white" alt="PostgreSQL">
  <img src="https://img.shields.io/badge/Docker-Containers-2496ED?style=for-the-badge&logo=docker&logoColor=white" alt="Docker">
  <img src="https://img.shields.io/badge/Jenkins-CI-D24939?style=for-the-badge&logo=jenkins&logoColor=white" alt="Jenkins">
</p>
<p>
  <img src="https://img.shields.io/badge/Kubernetes-Orchestration-326CE5?style=for-the-badge&logo=kubernetes&logoColor=white" alt="Kubernetes">
  <img src="https://img.shields.io/badge/Argo_CD-GitOps-EF7B4D?style=for-the-badge&logo=argo&logoColor=white" alt="Argo CD">
  <img src="https://img.shields.io/badge/Terraform-IaC-7B42BC?style=for-the-badge&logo=terraform&logoColor=white" alt="Terraform">
  <img src="https://img.shields.io/badge/Prometheus-Monitoring-E6522C?style=for-the-badge&logo=prometheus&logoColor=white" alt="Prometheus">
  <img src="https://img.shields.io/badge/Grafana-Dashboards-F46800?style=for-the-badge&logo=grafana&logoColor=white" alt="Grafana">
</p>

[Application Repository](https://github.com/malay-ranjan-panigrahi/shopsphere) ·
[Infrastructure Repository](https://github.com/malay-ranjan-panigrahi/shopsphere-infra) ·
[GitOps Repository](https://github.com/malay-ranjan-panigrahi/shopsphere-gitops)

</div>

---

## 📚 Table of Contents

- [🔎 Overview](#-overview)
- [🏗️ Architecture](#️-architecture)
- [✨ Application Capabilities](#-application-capabilities)
- [🧰 Technology Stack](#-technology-stack)
- [🗂️ Repository Organization](#️-repository-organization)
- [🚀 Quick Start](#-quick-start)
- [🐳 Docker Compose](#-docker-compose)
- [🧪 Database and Testing](#-database-and-testing)
- [⚙️ CI Pipeline — Jenkins](#️-ci-pipeline--jenkins)
- [☸️ Kubernetes and GitOps](#️-kubernetes-and-gitops)
- [🏗️ Infrastructure as Code](#️-infrastructure-as-code)
- [📊 Monitoring and Observability](#-monitoring-and-observability)
- [🔐 Security Practices](#-security-practices)
- [🛠️ Troubleshooting](#️-troubleshooting)
- [🧭 Roadmap](#-roadmap)
- [👤 Maintainer](#-maintainer)

---

## 🔎 Overview

**ShopSphere is more than an e-commerce application.** It is a hands-on project for bringing application development and DevOps practices together in one delivery workflow.

The application uses a React frontend, a FastAPI backend, and PostgreSQL for persistence. The surrounding platform demonstrates how source code, container images, infrastructure definitions, Kubernetes manifests, and monitoring configuration can be managed through separate but connected repositories.

| Engineering focus         | How ShopSphere addresses it                                                |
| :------------------------ | :------------------------------------------------------------------------- |
| Application delivery      | React frontend and FastAPI backend packaged as Docker images               |
| Repeatable environments   | Docker Compose for local multi-container development                       |
| Continuous integration    | Jenkins pipeline for linting, backend tests, image builds, and Trivy scans |
| Infrastructure automation | Terraform code maintained separately from application code                 |
| Kubernetes delivery       | Helm charts and Kubernetes resources stored in Git                         |
| GitOps                    | Argo CD reconciles the cluster with the GitOps repository                  |
| Observability             | Prometheus and Grafana configuration for cluster and workload metrics      |

> [!NOTE]
> This repository documents the application and its delivery design. Committing configuration to Git does not, by itself, provision AWS resources or deploy monitoring components. Those actions depend on the target environment and its credentials.

---

## 🏗️ Architecture

### 1. Application architecture

```mermaid
flowchart TD
    U[User / Browser] --> FE[React Frontend]
    FE --> N[Nginx Web Server / Reverse Proxy]
    N --> API[FastAPI Backend]
    API --> DB[(PostgreSQL 16)]
```

Nginx serves the built React application and reverse-proxies API requests to FastAPI. The backend uses PostgreSQL for persistent application data.

### 2. CI/CD and GitOps workflow

```mermaid
flowchart TD
    DEV[Developer] --> APP[ShopSphere GitHub Repository]
    APP --> J[Jenkins Pipeline]
    J --> L[Frontend Lint]
    J --> T[Backend Tests]
    L --> B[Docker Image Build]
    T --> B
    B --> S[Trivy Image Scan]
    S --> REG[Amazon ECR Public]
    REG --> V[Update Image Tags in GitOps Repository]
    V --> ARGO[Argo CD]
    ARGO --> K8S[Kubernetes Cluster]
```

The Jenkinsfile defines the ECR push and GitOps update stages. Those stages require the configured registry repositories and Jenkins credentials to be available.

### 3. Infrastructure and observability

```mermaid
flowchart LR
    TF[shopsphere-infra<br/>Terraform] --> AWS[AWS Infrastructure]
    GO[shopsphere-gitops<br/>Helm + Argo CD] --> K8S[Kubernetes Cluster]
    GO --> MON[Monitoring Resources]
    K8S --> PROM[Prometheus]
    PROM --> GRAF[Grafana Dashboards]
```

---

## ✨ Application Capabilities

The backend is organized into application domains including:

- 🔐 User authentication and account management
- 🛍️ Product catalogue
- 🛒 Shopping cart
- 📦 Orders and order items
- 💳 Payment-related functionality
- 🔔 Notifications

Automated backend tests cover authentication, cart, health, notifications, orders, payments, and products.

> Payment gateway integrations and external notification delivery require the corresponding provider configuration. The presence of application modules does not imply that a live third-party provider is configured.

---

## 🧰 Technology Stack

| Layer                  | Tools and technologies                        |
| :--------------------- | :-------------------------------------------- |
| Frontend               | React, Vite, React Router, Axios              |
| Web server             | Nginx                                         |
| Backend                | Python, FastAPI                               |
| ORM and migrations     | SQLAlchemy, Alembic                           |
| Authentication         | JWT                                           |
| Database               | PostgreSQL 16                                 |
| Containers             | Docker, Docker Compose                        |
| CI                     | Jenkins                                       |
| Image security         | Trivy                                         |
| Container registry     | Amazon ECR Public (configured in Jenkinsfile) |
| Infrastructure as Code | Terraform                                     |
| Orchestration          | Kubernetes                                    |
| Packaging              | Helm                                          |
| GitOps                 | Argo CD                                       |
| Metrics                | Prometheus                                    |
| Visualization          | Grafana                                       |
| Version control        | Git, GitHub                                   |

---

## 🗂️ Repository Organization

ShopSphere is maintained across three Git repositories to keep application code, infrastructure, and deployment configuration separate.

| Repository                                                                       | Responsibility                                                                |
| :------------------------------------------------------------------------------- | :---------------------------------------------------------------------------- |
| [shopsphere](https://github.com/malay-ranjan-panigrahi/shopsphere)               | Frontend, backend, Docker configuration, Jenkins pipeline, main documentation |
| [shopsphere-infra](https://github.com/malay-ranjan-panigrahi/shopsphere-infra)   | Terraform modules and AWS infrastructure configuration                        |
| [shopsphere-gitops](https://github.com/malay-ranjan-panigrahi/shopsphere-gitops) | Helm chart, Kubernetes resources, Argo CD Applications, monitoring resources  |

### Application repository structure

```text
shopsphere/
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── core/
│   │   ├── db/
│   │   ├── models/
│   │   ├── repositories/
│   │   ├── schemas/
│   │   └── services/
│   ├── alembic/
│   │   └── versions/
│   ├── tests/
│   ├── Dockerfile
│   ├── alembic.ini
│   └── requirements.txt
├── frontend/
│   ├── public/
│   ├── src/
│   ├── Dockerfile
│   ├── nginx.conf
│   └── package.json
├── jenkins/
│   └── Jenkinsfile
├── docker-compose.yml
├── .env.example
├── .gitignore
└── README.md
```

---

## 🚀 Quick Start

### Prerequisites

Install:

- Git
- Docker Engine
- Docker Compose plugin

For development outside containers, also install a Python version compatible with the backend dependencies and Node.js/npm compatible with the frontend project.

### Step 1 — Clone the repository

```bash
git clone https://github.com/malay-ranjan-panigrahi/shopsphere.git
cd shopsphere
```

### Step 2 — Configure environment variables

```bash
cp .env.example .env
cp backend/.env.example backend/.env
```

Edit both files and provide the values required by your environment. Set a strong, unique `SECRET_KEY` in `backend/.env` and ensure the database connection values match the Docker Compose configuration.

> [!IMPORTANT]
> Never commit `.env` files, database passwords, JWT secrets, AWS credentials, or GitHub tokens. Keep real credentials outside source control.

### Step 3 — Start the application

```bash
docker compose up -d --build
```

### Step 4 — Check running services

```bash
docker compose ps
```

### Step 5 — Open the application

| Component                       | Local URL                              |
| :------------------------------ | :------------------------------------- |
| Frontend                        | http://localhost:5173                  |
| Backend health (through Nginx)  | http://localhost:5173/health           |
| Database health (through Nginx) | http://localhost:5173/health/db        |
| Products API (through Nginx)    | http://localhost:5173/api/v1/products/ |
| FastAPI Swagger documentation   | http://localhost:8000/docs             |

The supplied Compose file binds the backend and PostgreSQL host ports to `127.0.0.1`.

---

## 🐳 Docker Compose

Docker Compose defines three services:

| Service    | Container name        | Responsibility                    |
| :--------- | :-------------------- | :-------------------------------- |
| `db`       | `shopsphere-postgres` | PostgreSQL 16 database            |
| `backend`  | `shopsphere-backend`  | FastAPI API service               |
| `frontend` | `shopsphere-frontend` | React application served by Nginx |

The backend waits for the database health check, and the frontend waits for the backend health check.

PostgreSQL data is stored in the external Docker volume `shopsphere_postgres_data`. Because it is declared as an external volume, it must exist before the stack starts on a new machine:

```bash
docker volume create shopsphere_postgres_data
```

### Common commands

```bash
# Start services
docker compose up -d

# Stop containers and remove the Compose network
docker compose down

# Show service status
docker compose ps

# Follow logs from all services
docker compose logs -f

# Follow logs for one service
docker compose logs -f backend
docker compose logs -f frontend
docker compose logs -f db

# Rebuild images and start services
docker compose up -d --build
```

The PostgreSQL volume is persistent and is not removed by the standard `docker compose down` command.

---

## 🧪 Database and Testing

### Database migrations

Alembic manages database schema changes.

```bash
# Apply migrations
docker compose exec backend alembic upgrade head

# Show current revision
docker compose exec backend alembic current

# Show migration history
docker compose exec backend alembic history
```

### Backend tests

Run the backend test suite inside the running backend container:

```bash
docker compose exec backend pytest
```

The Jenkins pipeline uses a separate temporary PostgreSQL database for CI migrations and tests. This isolates CI test data from the persistent development database.

---

## ⚙️ CI Pipeline — Jenkins

The pipeline definition is located at:

```text
jenkins/Jenkinsfile
```

### Pipeline stages

|  #  | Stage                    | What it does                                                                      |
| :-: | :----------------------- | :-------------------------------------------------------------------------------- |
|  1  | Checkout                 | Checks out application source code                                                |
|  2  | Frontend Lint            | Installs frontend dependencies and runs ESLint                                    |
|  3  | Backend Tests            | Starts temporary PostgreSQL, applies Alembic migrations, and runs pytest          |
|  4  | Docker Build             | Builds backend and frontend images                                                |
|  5  | Trivy Security Scan      | Scans both images for HIGH and CRITICAL vulnerabilities and archives JSON reports |
|  6  | Push to ECR Public       | Authenticates and pushes both images to Amazon ECR Public                         |
|  7  | Update GitOps Repository | Updates backend and frontend image tags in Helm values                            |

### Jenkins agent requirements

The Jenkins agent must have access to:

- Docker
- Git
- AWS CLI
- Trivy

The pipeline expects these Jenkins credential IDs:

| Credential ID         | Purpose                                           |
| :-------------------- | :------------------------------------------------ |
| `aws-ecr-public`      | AWS credentials for the ECR Public push stage     |
| `github-gitops-token` | GitHub token used to update the GitOps repository |

> [!WARNING]
> The ECR stage requires the registry repositories referenced in the Jenkinsfile to exist and be accessible. If the repositories or credentials are unavailable, the image-push stage and the subsequent GitOps image-tag update cannot complete. Configuration in the Jenkinsfile alone does not create those repositories.

---

## ☸️ Kubernetes and GitOps

Kubernetes delivery configuration is maintained in the [shopsphere-gitops repository](https://github.com/malay-ranjan-panigrahi/shopsphere-gitops).

It contains:

- ShopSphere Helm chart and values
- Kubernetes workload and service templates
- Argo CD Application definitions
- Prometheus/Grafana monitoring Application configuration
- Grafana dashboard ConfigMap

### GitOps deployment sequence

1. A developer pushes application source changes to GitHub.
2. Jenkins checks out the source and runs linting and backend tests.
3. Jenkins builds backend and frontend container images.
4. Trivy scans the images.
5. When registry access is configured and the push succeeds, Jenkins publishes the images to ECR Public.
6. Jenkins updates image tags in the GitOps Helm values file.
7. Argo CD detects the Git change and reconciles the Kubernetes cluster with the declared configuration.

The ShopSphere Argo CD Application is configured for automated synchronization, pruning, and self-healing.

> A GitOps commit is a desired-state change, not proof of a successful rollout. A working target cluster, Argo CD, image availability, registry access, and required Kubernetes secrets are also necessary.

---

## 🏗️ Infrastructure as Code

AWS infrastructure code is maintained separately in the [shopsphere-infra repository](https://github.com/malay-ranjan-panigrahi/shopsphere-infra).

Terraform is used to define infrastructure as code through reusable modules and environment-specific configuration.

Infrastructure provisioning is intentionally kept separate from application delivery. Review the infrastructure repository's documentation and Terraform plan before applying any changes to an AWS environment.

Terraform state and sensitive variable files must remain outside source control.

---

## 📊 Monitoring and Observability

Monitoring configuration is stored in the GitOps repository and uses:

- **Prometheus** — metrics collection and storage
- **Grafana** — dashboards and visualization
- **kube-prometheus-stack** — Helm chart for Kubernetes monitoring components
- **Grafana dashboard ConfigMap** — dashboard definition discovered by the Grafana dashboard sidecar

### Dashboard panels

The committed ShopSphere dashboard configuration includes panels intended to show:

| Panel          | Purpose                                 |
| :------------- | :-------------------------------------- |
| Cluster CPU    | CPU usage across the cluster            |
| Cluster memory | Memory usage across the cluster         |
| Pod CPU        | CPU usage grouped by pod                |
| Pod memory     | Memory usage grouped by pod             |
| Pod restarts   | Container restart counts grouped by pod |
| Running pods   | Number of pods in Running phase         |

### Deployment prerequisites and scope

- Committing monitoring YAML does not install Prometheus or Grafana in a cluster.
- Grafana configuration references a Kubernetes Secret named `grafana-admin-credentials`. Create it securely in the target cluster before deploying the monitoring application.
- Dashboard panels require the relevant Kubernetes and node metrics to be available.
- The current backend source does not contain an explicitly configured FastAPI Prometheus instrumentation endpoint. The committed dashboard is therefore focused on cluster and Kubernetes workload metrics, not full application-level HTTP metrics.

---

## 🔐 Security Practices

- Keep `.env` files out of Git.
- Never commit database passwords, JWT signing keys, AWS credentials, or GitHub tokens.
- Store CI/CD secrets in Jenkins Credentials.
- Use Kubernetes Secrets or an appropriate external secret-management solution for cluster credentials.
- Review Trivy findings before publishing container images.
- Keep Terraform state and sensitive variable files out of source control.
- Apply least-privilege IAM permissions to AWS and CI/CD identities.
- Review Terraform plans before applying infrastructure changes.

---

## 🛠️ Troubleshooting

<details>
<summary><strong>Container is unhealthy or not starting</strong></summary>

```bash
docker compose ps
docker compose logs --tail=100 backend
docker compose logs --tail=100 frontend
docker compose logs --tail=100 db
```

</details>

<details>
<summary><strong>Database connection fails</strong></summary>

Confirm that PostgreSQL is healthy and that the database name, username, password, and connection URL match the Compose environment.

```bash
docker compose ps db
docker compose logs --tail=100 db
```

</details>

<details>
<summary><strong>Frontend cannot reach the API</strong></summary>

Review `frontend/nginx.conf` and confirm that the backend container is healthy.

```bash
docker compose ps
docker compose logs --tail=100 backend
docker compose logs --tail=100 frontend
```

</details>

<details>
<summary><strong>Alembic migration fails</strong></summary>

Check the backend logs and database connection settings.

```bash
docker compose logs --tail=100 backend
docker compose exec backend alembic current
```

</details>

<details>
<summary><strong>Jenkins cannot push images or update GitOps</strong></summary>

Review the Jenkins console output, credential IDs, registry repository availability, AWS permissions, and GitHub token permissions. The ECR repositories referenced by the Jenkinsfile must exist before the image-push stage can succeed.

</details>

---

## 🧭 Roadmap

- [ ] Add application-level Prometheus instrumentation and HTTP request metrics
- [ ] Add alerting rules and notification integrations
- [ ] Introduce centralized application logging
- [ ] Improve automated image and dependency security reporting
- [ ] Integrate secure secret management for Kubernetes workloads
- [ ] Further harden CI/CD and add deployment verification

---

## 👤 Maintainer

<div align="center">

**Malay Ranjan Panigrahi**

[GitHub Profile](https://github.com/malay-ranjan-panigrahi) ·
[ShopSphere Repository](https://github.com/malay-ranjan-panigrahi/shopsphere)

<br>

**ShopSphere**  
_Full-Stack Engineering · DevOps Automation · GitOps · Cloud Infrastructure_

</div>
