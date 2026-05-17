# 🏗️ 3-Tier Production Stack — Nginx + Flask + PostgreSQL

A production-grade, containerized 3-tier web application demonstrating real-world DevOps practices including reverse proxying, network segmentation, health checks, persistent storage, and secrets management — all orchestrated with Docker Compose.

---

## 🏛️ Architecture Overview

```
Internet / Browser
       │
       ▼ port 80
┌──────────────────────────────────────────────────────────┐
│                  Docker Compose Environment               │
│                                                           │
│  ┌─────────────┐    ┌─────────────┐    ┌─────────────┐  │
│  │    Nginx    │───►│    Flask    │───►│  PostgreSQL │  │
│  │  Port: 80   │    │  Port: 5000 │    │  Port: 5432 │  │
│  │  (public)   │    │  (internal) │    │  (internal) │  │
│  └─────────────┘    └─────────────┘    └─────────────┘  │
│   Frontend Net       Backend Net        Backend Net only  │
└──────────────────────────────────────────────────────────┘
```

| Tier | Technology | Role |
|------|-----------|------|
| **Tier 1 — Presentation** | Nginx Alpine | Reverse proxy, traffic routing |
| **Tier 2 — Application** | Flask (Python 3.12-slim) | Business logic, REST API, DB interaction |
| **Tier 3 — Data** | PostgreSQL 15 | Persistent relational data storage |

---

## 📁 Project Structure

```
three-tier-app/
├── app/
│   ├── app.py              # Flask application
│   ├── requirements.txt    # Python dependencies
│   └── Dockerfile          # Python container image
├── nginx/
│   └── nginx.conf          # Reverse proxy configuration
├── docker-compose.yml      # Full stack orchestration
├── .env.example            # Environment variable template (safe to share)
├── .env                    # Real credentials — NEVER committed to Git
└── .gitignore              # Blocks .env from version control
```

---

## 🔑 Key DevOps Concepts Demonstrated

- **Reverse Proxy** — Nginx is the only public-facing service. Flask and PostgreSQL are completely internal and unreachable from outside the Docker network
- **Network Segmentation** — Two isolated Docker bridge networks (`frontend`, `backend`). PostgreSQL sits on the backend network only, inaccessible from the frontend
- **Health Checks with Dependency Chain** — All three services define Docker health checks. Flask waits for PostgreSQL to pass `pg_isready` before starting. Nginx waits for Flask. No race conditions.
- **Persistent Storage** — PostgreSQL data stored in a named Docker volume, surviving container restarts and full stack teardowns
- **Secrets Management** — All credentials loaded from `.env` at runtime. `docker-compose.yml` contains only `${VARIABLE}` placeholders — zero hardcoded secrets in any tracked file
- **Service Discovery** — Containers resolve each other by service name via Docker's embedded DNS. No hardcoded IPs anywhere

---

## ⚙️ Prerequisites

- Docker Engine 24+
- Docker Compose v2+

---

## 🚀 Quick Start

**1. Clone the repository:**
```bash
git clone https://github.com/<your-username>/three-tier-app.git
cd three-tier-app
```

**2. Create your environment file from the template:**
```bash
cp .env.example .env
```

**3. Edit `.env` with your own credentials:**
```bash
DB_HOST=postgres
DB_PORT=5432
DB_NAME=myappdb
DB_USER=admin
DB_PASSWORD=YourStrongPassword123!
POSTGRES_DB=myappdb
POSTGRES_USER=admin
POSTGRES_PASSWORD=YourStrongPassword123!
```

**4. Build and start the full stack:**
```bash
docker compose up --build -d
```

**5. Open in browser:**
```
http://localhost
```

---

## 🔍 Verifying the Stack

**Check all services are running and healthy:**
```bash
docker compose ps
```

**Test the endpoints:**
```bash
curl http://localhost               # main app
curl http://localhost/health        # Flask health check
curl http://localhost/nginx-health  # Nginx health check
```

**Follow live logs:**
```bash
docker compose logs -f              # all services
docker compose logs -f app          # Flask only
docker compose logs -f postgres     # PostgreSQL only
```

**Access the database directly:**
```bash
docker compose exec postgres psql -U admin -d myappdb
```

Inside psql:
```sql
SELECT COUNT(*) FROM visits;
SELECT * FROM visits ORDER BY visited_at DESC LIMIT 5;
\q
```

---

## 📊 Health Check Startup Chain

Services start in a strict dependency order — each waits for the previous to be fully ready:

```
Step 1: postgres container starts
        └── pg_isready runs every 10s → passes ✅

Step 2: Flask starts ONLY after postgres is healthy
        └── /health endpoint checked every 15s → passes ✅

Step 3: Nginx starts ONLY after Flask is healthy
        └── /nginx-health checked every 10s → passes ✅
        └── Traffic now flows end-to-end
```

---

## 🔒 Network Segmentation

| Service | Frontend Network | Backend Network | Reachable from Browser |
|---------|:---:|:---:|:---:|
| Nginx | ✅ | ✅ | ✅ Port 80 |
| Flask | ❌ | ✅ | ❌ Internal only |
| PostgreSQL | ❌ | ✅ | ❌ Internal only |

---

## 🛑 Managing the Stack

```bash
# Stop all containers (data preserved in volume)
docker compose down

# Stop and delete all data (full reset)
docker compose down -v

# Rebuild only the Flask app after a code change
docker compose up --build -d app
```

---

## 🌐 AWS Production Equivalent

| Docker Component | AWS Equivalent |
|---|---|
| Nginx container | Application Load Balancer (ALB) |
| Flask container | ECS Fargate Task / EC2 instance |
| PostgreSQL container | Amazon RDS (PostgreSQL) |
| Docker named volume | Amazon EBS / RDS persistent storage |
| Frontend/Backend networks | VPC Public & Private Subnets + Security Groups |
| `.env` file | AWS Secrets Manager / SSM Parameter Store |
| Docker health checks | ALB Target Group Health Checks |

---

## 🛠️ Tech Stack

![Docker](https://img.shields.io/badge/Docker-2496ED?style=flat&logo=docker&logoColor=white)
![Nginx](https://img.shields.io/badge/Nginx-009639?style=flat&logo=nginx&logoColor=white)
![Python](https://img.shields.io/badge/Python_3.12-3776AB?style=flat&logo=python&logoColor=white)
![Flask](https://img.shields.io/badge/Flask-000000?style=flat&logo=flask&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL_15-336791?style=flat&logo=postgresql&logoColor=white)
