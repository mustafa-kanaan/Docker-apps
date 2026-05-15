# 🐳 Multi-Stage Docker Build — Python Flask App

A demonstration of **multi-stage Docker builds** for Python applications, showing how to dramatically reduce image size without sacrificing functionality. This is a standard best practice used by DevOps, Platform, and SRE engineers in production environments.

---

## 📌 Why Multi-Stage Builds?

When building a Python application, the build process requires tools that are **not needed at runtime**:

| Phase | What's Needed | Examples |
|-------|--------------|---------|
| **Build time** | Compilers, pip, build headers, cache | `gcc`, `build-essential`, pip cache |
| **Run time** | Python interpreter + installed packages only | `flask`, `requests`, etc. |

A standard single-stage build keeps **both** phases in the final image — resulting in a bloated image that ships compilers and caches your users never need.

Multi-stage builds solve this by using **two separate `FROM` stages**:
1. A full, heavy image to install and compile everything
2. A minimal, clean image that receives only the finished output

---

## 📁 Project Structure

```
my-flask-app/
├── app.py
├── requirements.txt
├── Dockerfile
└── .dockerignore
```

---

## 🐍 Application Files

**`app.py`**
```python
from flask import Flask

app = Flask(__name__)

@app.route("/")
def home():
    return "Hello from a lean Docker container!"

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
```

**`requirements.txt`**
```
flask==3.0.0
```

---

## 🏗️ The Dockerfile — Annotated

```dockerfile
# =========================================================
# STAGE 1: "The Workshop" (build environment)
# =========================================================
# python:3.12 is a full Debian-based image (~1GB)
# It includes pip, gcc, build tools — everything needed
# to install Python packages that may require compilation.
FROM python:3.12 AS builder

WORKDIR /app

# Copy only requirements first — this leverages Docker's
# layer caching. If requirements.txt hasn't changed,
# Docker reuses the cached layer and skips re-installing.
COPY requirements.txt .

# --user installs packages into /root/.local instead of
# system-wide. This makes them easy to copy as a single
# clean directory into the next stage.
RUN pip install --user -r requirements.txt

# =========================================================
# STAGE 2: "The Clean Shipping Box" (production image)
# =========================================================
# python:3.12-alpine is a minimal Alpine Linux image (~50MB)
# It contains ONLY what's needed to run Python — no build
# tools, no pip, no package cache.
FROM python:3.12-alpine

WORKDIR /app

# Copy ONLY the installed packages from Stage 1.
# The --from=builder flag references the named stage above.
# Nothing else from Stage 1 comes with it — no compilers,
# no cache, no pip itself.
COPY --from=builder /root/.local /root/.local

# Copy your application source code.
COPY . .

# Ensure packages installed with --user are on the PATH.
ENV PATH=/root/.local/bin:$PATH

EXPOSE 5000

CMD ["python", "app.py"]
```

---

## 📦 .dockerignore

The `.dockerignore` file tells Docker which files to **exclude** from the build context — the set of files sent to the Docker engine when you run `docker build`. Excluding unnecessary files speeds up builds and prevents secrets from leaking into the image.

```
# Version control — never needed inside an image
.git
.gitignore

# Python bytecode and caches — auto-generated, not needed
__pycache__
*.pyc
*.pyo
.cache

# Environment files — CRITICAL: prevents secrets from leaking into the image
.env
*.env

# Logs — runtime artifacts, not source files
*.log
logs/

# Test files — not needed in a production image
tests/
test_*.py

# Documentation — not needed at runtime
*.md
docs/

# IDE config files
.vscode/
.idea/
```

> ⚠️ **Security note:** Always add `.env` to `.dockerignore`. If your `.env` contains AWS keys or database passwords and you run `COPY . .`, those secrets get baked into the image — anyone who pulls it can extract them by running `cat .env` inside a container.

---

## 🚀 Build & Run

```bash
# Build the image
docker build -t flask-multistage:v1 .

# Run the container
docker run -d -p 5000:5000 --name flask-app flask-multistage:v1

# Visit the app
curl http://localhost:5000
```

---

## 📊 Size Comparison — Where the Savings Come From

| Build Approach | Base Image | What's Inside | Typical Size |
|----------------|------------|---------------|--------------|
| ❌ Single-stage | `python:3.12` | App + packages + pip + gcc + build tools + caches | ~1.1 – 1.3 GB |
| ✅ Multi-stage | `python:3.12-alpine` | App + packages only | ~80 – 150 MB |

**Result: ~8–10x smaller image.**



### Why Does Stage 1 Disappear?

This is the key insight. Docker builds images in **layers**. In a single-stage build, even if you clean up files with `RUN rm -rf /tmp/cache`, the deleted files still exist in an earlier layer — the image remains large.

Multi-stage takes a completely different approach: **Stage 2 is a brand new image from scratch.** It is physically impossible for Stage 2 to contain anything from Stage 1 unless you explicitly use `COPY --from=builder`. The entire build environment is discarded automatically.

---

## 🔁 Layer Caching Optimization

The order of instructions in a Dockerfile matters. Docker caches each layer and only rebuilds from the point where something changes.

```dockerfile
# ✅ GOOD — requirements.txt changes rarely, app code changes often
COPY requirements.txt .
RUN pip install --user -r requirements.txt
COPY . .   # ← Only app code changed? pip install layer is reused from cache

# ❌ BAD — copying everything first invalidates pip cache on every code change
COPY . .
RUN pip install --user -r requirements.txt
```

Placing `COPY requirements.txt` before `COPY . .` can save **minutes per build** in CI/CD pipelines like Jenkins.

---

## 🛠️ Tech Stack

- Python 3.12
- Flask 3.0
- Docker (multi-stage build)
- Base images: `python:3.12` (build) · `python:3.12-alpine` (runtime)
