# ShopSphere

A full-stack e-commerce application built with React, FastAPI, and PostgreSQL, containerized using Docker and Docker Compose.

## Technology Stack

### Frontend

- React
- Vite
- React Router
- Axios
- Nginx

### Backend

- Python
- FastAPI
- SQLAlchemy
- Alembic
- JWT Authentication

### Database

- PostgreSQL 16

### DevOps

- Docker
- Docker Compose
- Git
- GitHub

## Project Structure

```text
shopsphere/
├── backend/
│   ├── app/
│   ├── alembic/
│   ├── tests/
│   ├── Dockerfile
│   └── requirements.txt
├── frontend/
│   ├── public/
│   ├── src/
│   ├── Dockerfile
│   └── nginx.conf
├── helm/
├── docker-compose.yml
├── .env.example
├── .gitignore
└── README.md
```

## Application Architecture

```text
             User Browser
                  |
                  v
          Frontend (React)
                  |
                  v
             Nginx Proxy
                  |
                  v
           FastAPI Backend
                  |
                  v
             PostgreSQL
```

Nginx serves the React frontend and reverse-proxies API requests to the FastAPI backend.

## Prerequisites

- Docker
- Docker Compose
- Git

## Getting Started

### 1. Clone Repository

```bash
git clone https://github.com/malay-ranjan-panigrahi/shopsphere.git
cd shopsphere
```

### 2. Configure Environment Variables

Create the root environment file:

```bash
cp .env.example .env
```

Configure the required values in `.env`.

Configure backend environment variables using:

```bash
cp backend/.env.example backend/.env
```

Set a strong, unique `SECRET_KEY` in `backend/.env`.

### 3. Start Application

```bash
docker compose up -d --build
```

### 4. Check Container Status

```bash
docker compose ps
```

### 5. Access Application

| Component         | URL                                    |
| ----------------- | -------------------------------------- |
| Frontend          | http://localhost:5173                  |
| Backend Health    | http://localhost:5173/health           |
| Database Health   | http://localhost:5173/health/db        |
| API Products      | http://localhost:5173/api/v1/products/ |
| API Documentation | http://localhost:8000/docs             |

## Useful Docker Commands

Start containers:

```bash
docker compose up -d
```

Stop containers:

```bash
docker compose down
```

View logs:

```bash
docker compose logs -f
```

View individual service logs:

```bash
docker compose logs -f backend
docker compose logs -f frontend
docker compose logs -f db
```

Rebuild application:

```bash
docker compose up -d --build
```

## Database Migrations

Run Alembic migrations:

```bash
docker compose exec backend alembic upgrade head
```

## Testing

Run backend tests:

```bash
docker compose exec backend pytest
```

## Security Notes

- Never commit `.env` files.
- Never expose JWT secret keys or database credentials.
- Use `.env.example` for documenting required environment variables.
- Keep production credentials outside source control.

## Future DevOps Roadmap

- Jenkins CI Pipeline
- Docker Image Security Scanning with Trivy
- AWS Elastic Container Registry (ECR)
- Terraform Infrastructure as Code
- Amazon EKS
- Helm-based Kubernetes Deployments
- Argo CD GitOps
- Prometheus and Grafana Monitoring

---

**Project:** ShopSphere
**Backend:** FastAPI
**Frontend:** React
**Database:** PostgreSQL
