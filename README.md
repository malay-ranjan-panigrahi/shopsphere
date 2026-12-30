# ShopSphere

A full-stack e-commerce application built with **React**, **FastAPI**, and **PostgreSQL**, with a DevOps delivery workflow using **Docker, Jenkins, Kubernetes, Helm, Argo CD, Terraform, Prometheus, and Grafana**.

ShopSphere is designed as a practical end-to-end cloud-native project: application development, containerization, CI automation, infrastructure as code, GitOps-based Kubernetes delivery, and observability configuration are maintained across three Git repositories.

> **Project status:** Application, Jenkins pipeline code, Terraform code, GitOps configuration, and monitoring configuration are maintained in their respective repositories. Prometheus/Grafana deployment and AWS resources should be treated as environment-dependent; pushing configuration to Git does not itself deploy them.

---

## Table of Contents

- [Project Overview](#project-overview)
- [Architecture](#architecture)
- [Technology Stack](#technology-stack)
- [Application Capabilities](#application-capabilities)
- [Repositories](#repositories)
- [Repository Structure](#repository-structure)
- [Local Development](#local-development)
- [Docker Compose](#docker-compose)
- [Database Migrations](#database-migrations)
- [Testing](#testing)
- [CI Pipeline with Jenkins](#ci-pipeline-with-jenkins)
- [Kubernetes and GitOps Delivery](#kubernetes-and-gitops-delivery)
- [Infrastructure as Code](#infrastructure-as-code)
- [Monitoring and Observability](#monitoring-and-observability)
- [Security Practices](#security-practices)
- [Troubleshooting](#troubleshooting)
- [Roadmap](#roadmap)

---

## Project Overview

ShopSphere provides an e-commerce application with a React-based user interface, a Python FastAPI backend, and PostgreSQL persistence.

The application repository contains the frontend and backend source code, Docker build definitions, Docker Compose configuration, and Jenkins pipeline.

The supporting repositories separate infrastructure provisioning from Kubernetes application delivery:

1. **Application repository** — application source code and CI pipeline.
2. **Infrastructure repository** — Terraform modules and environment configuration for AWS infrastructure.
3. **GitOps repository** — Helm-based Kubernetes configuration and Argo CD Application definitions, including monitoring resources.

This separation keeps application changes, infrastructure changes, and deployment configuration independently version-controlled.

## Architecture

### Application architecture

```text
                         User
                          |
                          v
                    Web Browser
                          |
                          v
                React Frontend (Vite)
                          |
                          v
                  Nginx Web Server
                  / reverse proxy
                          |
                          v
                  FastAPI Backend
                          |
                          v
                    PostgreSQL
```

Nginx serves the built React frontend and reverse-proxies API requests to the FastAPI backend. The backend uses PostgreSQL for persistent application data.

### DevOps delivery architecture

```text
                 Developer
                     |
                     v
             Application GitHub Repo
                     |
                     v
               Jenkins Pipeline
                     |
          +----------+-----------+
          |          |           |
          v          v           v
      Frontend    Backend     Trivy
        Lint       Tests      Scan
          |          |           |
          +----------+-----------+
                     |
                     v
              Docker Image Build
                     |
                     v
             Container Registry
                     |
                     v
           Update GitOps Helm Values
                     |
                     v
             GitOps GitHub Repo
                     |
                     v
                  Argo CD
                     |
                     v
             Kubernetes Cluster
```

The Jenkinsfile currently defines an Amazon ECR Public image-push stage and updates the image tags in the GitOps Helm values file. Running that part of the pipeline requires the configured registry repositories and Jenkins credentials to exist.

### Infrastructure and monitoring relationship

```text
       Infrastructure GitHub Repo
                  |
                  v
               Terraform
                  |
                  v
          AWS Infrastructure

       GitOps GitHub Repository
                  |
          +-------+--------+
          |                |
          v                v
    ShopSphere Helm    Monitoring
       Release          Resources
          |                |
          v                v
      Kubernetes       Prometheus
                           |
                           v
                        Grafana
```

The monitoring configuration uses the Prometheus Community `kube-prometheus-stack` Helm chart and a Grafana dashboard provisioned through a Kubernetes ConfigMap.

---

## Technology Stack

| Area                       | Technologies                                       |
| -------------------------- | -------------------------------------------------- |
| Frontend                   | React, Vite, React Router, Axios                   |
| Web server / reverse proxy | Nginx                                              |
| Backend                    | Python, FastAPI                                    |
| ORM and migrations         | SQLAlchemy, Alembic                                |
| Authentication             | JWT                                                |
| Database                   | PostgreSQL 16                                      |
| Containerization           | Docker, Docker Compose                             |
| CI pipeline                | Jenkins                                            |
| Code and image security    | Trivy                                              |
| Container registry         | Amazon ECR Public (configured in Jenkins pipeline) |
| Infrastructure as Code     | Terraform                                          |
| Container orchestration    | Kubernetes                                         |
| Kubernetes packaging       | Helm                                               |
| GitOps continuous delivery | Argo CD                                            |
| Monitoring                 | Prometheus                                         |
| Dashboards                 | Grafana                                            |
| Source control             | Git, GitHub                                        |

---

## Application Capabilities

The backend source is organized around the following application domains:

- User authentication and account management
- Product catalogue
- Shopping cart
- Orders and order items
- Payment-related functionality
- Notifications

The backend includes automated tests for authentication, cart, health, notifications, orders, payments, and products.

> Payment gateway integrations and external notification delivery depend on their corresponding environment configuration and provider setup. The presence of application modules does not imply that a live third-party provider is configured.

---

## Repositories

ShopSphere is maintained across three repositories:

| Repository                | Responsibility                                                                             | Link                                                                             |
| ------------------------- | ------------------------------------------------------------------------------------------ | -------------------------------------------------------------------------------- |
| ShopSphere                | Frontend, backend, Docker configuration, Jenkins pipeline                                  | [shopsphere](https://github.com/malay-ranjan-panigrahi/shopsphere)               |
| ShopSphere Infrastructure | Terraform infrastructure code                                                              | [shopsphere-infra](https://github.com/malay-ranjan-panigrahi/shopsphere-infra)   |
| ShopSphere GitOps         | Helm charts, Kubernetes delivery configuration, Argo CD applications, monitoring resources | [shopsphere-gitops](https://github.com/malay-ranjan-panigrahi/shopsphere-gitops) |

---

## Repository Structure

The application repository is organized as follows:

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

The Terraform and GitOps configurations are maintained in their own repositories rather than duplicated in this application repository.

---

## Local Development

### Prerequisites

Install the following tools:

- Git
- Docker Engine
- Docker Compose plugin

For development directly on the host, also install:

- Python compatible with the backend dependencies
- Node.js and npm compatible with the frontend project

### 1. Clone the application repository

```bash
git clone https://github.com/malay-ranjan-panigrahi/shopsphere.git
cd shopsphere
```

### 2. Configure environment variables

Create the root environment file:

```bash
cp .env.example .env
```

Create the backend environment file:

```bash
cp backend/.env.example backend/.env
```

Review both files and set the values required by the application. Use a strong, unique `SECRET_KEY` for JWT signing and configure database connection values consistently with the Docker Compose setup.

**Do not commit `.env` files or real credentials.** The example files should contain placeholders, not secrets.

### 3. Start the application

Build the images and start the services:

```bash
docker compose up -d --build
```

### 4. Check service status

```bash
docker compose ps
```

### 5. Access the application

The current Docker Compose port mappings expose the services on localhost:

| Component                                       | Local address                          |
| ----------------------------------------------- | -------------------------------------- |
| Frontend                                        | http://localhost:5173                  |
| Backend API through frontend Nginx proxy        | http://localhost:5173                  |
| Backend health endpoint through frontend proxy  | http://localhost:5173/health           |
| Database health endpoint through frontend proxy | http://localhost:5173/health/db        |
| Products API through frontend proxy             | http://localhost:5173/api/v1/products/ |
| FastAPI interactive API documentation           | http://localhost:8000/docs             |

The backend and PostgreSQL host ports are bound to `127.0.0.1` in the supplied Compose configuration.

---

## Docker Compose

Docker Compose defines three application services:

| Service    | Container             | Purpose                           |
| ---------- | --------------------- | --------------------------------- |
| `db`       | `shopsphere-postgres` | PostgreSQL 16 database            |
| `backend`  | `shopsphere-backend`  | FastAPI application               |
| `frontend` | `shopsphere-frontend` | React application served by Nginx |

The backend waits for the database health check, and the frontend waits for the backend health check. PostgreSQL data is stored in the external Docker volume `shopsphere_postgres_data`.

> The external volume must already exist before starting the Compose project. Docker Compose will not create an external volume automatically.

If the volume has not been created on a new machine, create it before starting the stack:

```bash
docker volume create shopsphere_postgres_data
```

### Useful commands

Start services:

```bash
docker compose up -d
```

Stop and remove containers and the Compose network:

```bash
docker compose down
```

View service status:

```bash
docker compose ps
```

Follow logs from all services:

```bash
docker compose logs -f
```

Follow logs for an individual service:

```bash
docker compose logs -f backend
docker compose logs -f frontend
docker compose logs -f db
```

Rebuild and restart:

```bash
docker compose up -d --build
```

The named PostgreSQL volume is persistent and is not removed by the standard `docker compose down` command.

---

## Database Migrations

Alembic manages database schema migrations.

Apply all migrations up to the latest revision:

```bash
docker compose exec backend alembic upgrade head
```

Check the current migration revision:

```bash
docker compose exec backend alembic current
```

Review migration history:

```bash
docker compose exec backend alembic history
```

---

## Testing

The backend test suite uses `pytest`.

Run backend tests inside the running backend container:

```bash
docker compose exec backend pytest
```

The Jenkins pipeline also creates an isolated, temporary PostgreSQL database for backend migrations and tests. This keeps CI test data separate from the application's persistent development database.

---

## CI Pipeline with Jenkins

The Jenkins pipeline is defined in:

```text
jenkins/Jenkinsfile
```

The current pipeline contains these stages:

| Stage                    | Purpose                                                                           |
| ------------------------ | --------------------------------------------------------------------------------- |
| Checkout                 | Checks out the application source                                                 |
| Frontend Lint            | Installs frontend dependencies and runs ESLint                                    |
| Backend Tests            | Starts temporary PostgreSQL, applies Alembic migrations, and runs pytest          |
| Docker Build             | Builds backend and frontend Docker images                                         |
| Trivy Security Scan      | Scans both images for HIGH and CRITICAL vulnerabilities and archives JSON reports |
| Push to ECR Public       | Authenticates to Amazon ECR Public and pushes both images                         |
| Update GitOps Repository | Updates backend and frontend image tags in the GitOps Helm values file            |

### Pipeline prerequisites

The Jenkins agent must have access to the tools used by the pipeline, including:

- Docker
- Git
- AWS CLI
- Trivy

The pipeline also expects Jenkins credentials with these IDs:

| Jenkins credential ID | Purpose                                                  |
| --------------------- | -------------------------------------------------------- |
| `aws-ecr-public`      | AWS credentials used by the ECR Public push stage        |
| `github-gitops-token` | GitHub token used to push the updated GitOps Helm values |

The ECR push stage requires the configured ECR Public repositories to exist and be accessible. If those repositories or credentials are not available, that stage and the subsequent image-tag update workflow cannot complete successfully. Do not treat the pipeline as fully operational in an environment where these dependencies have not been provisioned.

---

## Kubernetes and GitOps Delivery

Kubernetes application delivery configuration is maintained in the separate GitOps repository.

**GitOps repository:** [shopsphere-gitops](https://github.com/malay-ranjan-panigrahi/shopsphere-gitops)

The repository contains:

- ShopSphere Helm chart and values
- Kubernetes workload and service templates
- Argo CD Application definitions
- Monitoring Argo CD Application definition
- Grafana dashboard ConfigMap

### Delivery flow

1. A developer pushes application changes to the ShopSphere repository.
2. Jenkins checks out the source and runs frontend linting and backend tests.
3. Jenkins builds the backend and frontend container images.
4. Trivy scans the images.
5. When the registry stage is configured and succeeds, Jenkins pushes the images to ECR Public.
6. Jenkins updates the image tags in the ShopSphere Helm values file in the GitOps repository.
7. Argo CD detects the GitOps repository change and reconciles the Kubernetes application to the declared configuration.

Argo CD is configured to use automated synchronization with pruning and self-healing for the ShopSphere application. Kubernetes deployment configuration remains version-controlled in Git.

> A GitOps configuration commit does not guarantee a successful deployment. The target cluster, Argo CD, image registry access, image availability, and required secrets must be configured and healthy.

---

## Infrastructure as Code

AWS infrastructure code is maintained separately:

**Infrastructure repository:** [shopsphere-infra](https://github.com/malay-ranjan-panigrahi/shopsphere-infra)

Terraform is used to define and manage infrastructure as code. The repository contains reusable infrastructure modules and environment-specific configuration.

Keep infrastructure state and secret-bearing variable files out of source control. Follow the infrastructure repository's README for backend configuration, initialization, planning, and apply procedures.

This application README intentionally does not provide Terraform apply commands because infrastructure provisioning is managed independently and should be performed only after reviewing the target environment and plan.

---

## Monitoring and Observability

Monitoring configuration is maintained in the GitOps repository.

The monitoring stack is based on:

- **Prometheus** — metrics collection and storage
- **Grafana** — dashboards and visualization
- **kube-prometheus-stack** — Helm chart used to package the Kubernetes monitoring components
- **Grafana dashboard ConfigMap** — dashboard definition provisioned through Kubernetes labels and the Grafana dashboard sidecar

The committed ShopSphere dashboard configuration includes panels intended to display:

- Cluster CPU usage
- Cluster memory usage
- Pod CPU usage
- Pod memory usage
- Pod container restart counts
- Running pod count

The monitoring Argo CD Application references the Prometheus Community Helm chart. A separate Argo CD Application manages the dashboard ConfigMap resources.

### Important monitoring notes

- Monitoring YAML files being present in Git does not mean the monitoring stack has been installed in a cluster.
- The Grafana admin credential is referenced through a Kubernetes Secret named `grafana-admin-credentials`; create that Secret securely in the target cluster before deploying the monitoring application.
- The dashboard panels depend on the corresponding Kubernetes and node metrics being available.
- The current backend source does not include an explicitly configured FastAPI Prometheus instrumentation endpoint. Therefore, the committed dashboard configuration should be understood as Kubernetes/cluster/pod monitoring, not complete application-level HTTP metrics monitoring.

---

## Security Practices

- Keep `.env` files out of Git.
- Never commit database passwords, JWT signing keys, AWS credentials, or GitHub tokens.
- Use Jenkins Credentials for pipeline secrets.
- Use Kubernetes Secrets or an appropriate external secret-management solution for cluster credentials.
- Review Trivy findings before publishing container images.
- Keep Terraform state and sensitive variable files out of source control.
- Use least-privilege IAM permissions for AWS and CI/CD access.
- Review infrastructure plans before applying changes.

---

## Troubleshooting

### A container is not healthy

Inspect service status and logs:

```bash
docker compose ps
docker compose logs --tail=100 backend
docker compose logs --tail=100 frontend
docker compose logs --tail=100 db
```

### Database connection fails

Confirm that the database service is healthy and that the configured database name, username, password, and connection URL match the Compose environment.

```bash
docker compose ps db
docker compose logs --tail=100 db
```

### Frontend cannot reach the API

Check the Nginx reverse-proxy configuration in `frontend/nginx.conf` and confirm that the backend container is healthy.

```bash
docker compose ps
docker compose logs --tail=100 backend
docker compose logs --tail=100 frontend
```

### Alembic migration fails

Inspect the backend logs and verify the database connection configuration before retrying the migration.

```bash
docker compose logs --tail=100 backend
docker compose exec backend alembic current
```

### Jenkins cannot push images or update GitOps

Check the Jenkins console output, credential IDs, registry repository availability, AWS permissions, and GitHub token permissions. The ECR repositories referenced by the Jenkinsfile must exist before the image-push stage can succeed.

---

## Roadmap

Potential future improvements include:

- Application-level Prometheus instrumentation and HTTP request metrics
- Alerting rules and notification integrations
- Centralized application logging
- Automated image vulnerability and dependency reporting
- Secure secret management for Kubernetes workloads
- Further CI/CD hardening and deployment verification

---

## Maintainer

**Malay Ranjan Panigrahi**

- GitHub: [malay-ranjan-panigrahi](https://github.com/malay-ranjan-panigrahi)
- Project: [ShopSphere](https://github.com/malay-ranjan-panigrahi/shopsphere)

---

<p align="center">
  <strong>ShopSphere</strong><br>
  Full-Stack Development • DevOps Automation • GitOps • Cloud Infrastructure
</p>
