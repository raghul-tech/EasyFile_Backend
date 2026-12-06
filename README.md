<p align="center">
  <img src="https://easy-file.in/_next/image?url=%2Feasyfile-brand.png&w=256&q=75" alt="EasyFile Logo" width="240" />
</p>

<p align="center">
  <strong>High-performance, in-memory file transformation, document conversion, and analytics backend API.</strong>
</p>

<p align="center">
  <a href="https://easy-file.in" target="_blank"><strong>🌐 Live Web App (easy-file.in)</strong></a> •
  <a href="#-architecture--system-design">Architecture</a> •
  <a href="#-key-features">Key Features</a> •
  <a href="#-api-reference">API Reference</a> •
  <a href="#-quick-start">Quick Start</a> •
  <a href="#-docker-deployment">Docker</a>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python" />
  <img src="https://img.shields.io/badge/Django-5.1-092E20?style=for-the-badge&logo=django&logoColor=white" alt="Django" />
  <img src="https://img.shields.io/badge/Django_REST_Framework-3.15-red?style=for-the-badge&logo=django&logoColor=white" alt="DRF" />
  <img src="https://img.shields.io/badge/Celery-5.3-37814A?style=for-the-badge&logo=celery&logoColor=white" alt="Celery" />
  <img src="https://img.shields.io/badge/Redis-7-DC382D?style=for-the-badge&logo=redis&logoColor=white" alt="Redis" />
  <img src="https://img.shields.io/badge/PostgreSQL-16-336791?style=for-the-badge&logo=postgresql&logoColor=white" alt="PostgreSQL" />
  <img src="https://img.shields.io/badge/Docker-Ready-2496ED?style=for-the-badge&logo=docker&logoColor=white" alt="Docker" />
</p>

---

## 📌 Overview

**EasyFile Backend** powers the EasyFile processing engine. It is engineered to perform fast, scalable file conversions, compression, and manipulations with minimal server latency and memory overhead.

Instead of writing temporary files to disk for standard jobs, operations are piped **in-memory** using byte streams and stream buffers, while CPU-intensive operations (such as multi-page spreadsheet conversions and media cleanup) are offloaded asynchronously to a **Celery & Redis** task pipeline.

---

## 🏗️ Architecture & System Design

```
                     ┌────────────────────────────────┐
                     │     Frontend Client (Web)      │
                     │  (Next.js / React / Netlify)   │
                     └───────────────┬────────────────┘
                                     │ HTTP (Multipart / JSON)
                                     ▼
                     ┌────────────────────────────────┐
                     │   Django REST Framework API    │
                     │  - Request Origin Check Guard  │
                     │  - MIME & Size Validators      │
                     │  - Anonymous Visitor Tracking  │
                     └───────┬──────────────┬─────────┘
                             │              │
           Synchronous Path  │              │ Asynchronous Path (Job ID)
          (Stream in-memory) │              │
                             ▼              ▼
            ┌───────────────────┐    ┌────────────────────┐
            │ In-Memory Engines │    │   Redis Broker     │
            │  - Pillow (Images)│    └─────────┬──────────┘
            │  - Ghostscript    │              │
            └─────────┬─────────┘              ▼
                      │              ┌────────────────────┐
                      │              │   Celery Workers   │
                      │              │ - Excel to PDF     │
                      │              │ - Scheduled Clean  │
                      ▼              └─────────┬──────────┘
             Direct Byte Stream                ▼
             Response to Client         Task Status / Polling
```

---

## 🚀 Key Engineering Highlights

### 1. In-Memory Processing Pipeline
- **Zero Disk Latency:** Standard image conversions, resizing, and optimizations are computed completely in RAM buffers (`io.BytesIO`) using **Pillow** and stream pipes.
- **Strict Validation:** File validation combines extension checking with deep magic-byte inspection (`filetype`) to protect against disguised binary payloads.

### 2. Asynchronous Job Delegation (Celery + Redis)
- Heavy conversions (e.g. `Excel to PDF`) decouple client requests via asynchronous task IDs (`convert_excel_to_pdf_task`).
- Dedicated status endpoint (`/filetools/excel-to-pdf/<task_id>`) for real-time polling.
- Scheduled maintenance jobs via **Celery Beat** (e.g., daily automated cleanup of stale media temp files).

### 3. Industry-Standard Anonymous & Auth User Tracking
- Every tool execution is captured through a unified `FileToolActivityLogMixin`.
- Tracks IP address, geographic location metadata, tool slug, response status, processed file sizes, and processing errors.
- Non-authenticated visitors receive persistent tracking tokens so guest usage metrics can be tracked accurately without forcing friction or mandatory sign-up.

### 4. Robust Authentication & Access Control
- Custom User model (`apps.access.User`) with role-based permissions.
- **Passwordless / Secure Sign-up:** One-Time Passwords (OTP) delivered via transactional email using **Brevo (Anymail / SMTP)**.
- **Social Auth:** Native Google OAuth 2.0 exchange workflow.

---

## 🛠️ Tech Stack & Dependencies

| Category | Technology |
|---|---|
| **Language** | Python 3.11+ |
| **Framework** | Django 5.1, Django REST Framework 3.15 |
| **Distributed Queue** | Celery 5.3 + Celery Beat |
| **Cache & Message Broker** | Redis 7 |
| **Database** | PostgreSQL |
| **Document & Image Engines**| Pillow (PIL), Ghostscript, OpenPyXL, LibreOffice |
| **Process Management** | Supervisord |
| **API Documentation** | drf-spectacular (OpenAPI 3.0 / Swagger) |
| **Containerization** | Docker, Docker Compose |

---

## 📂 Repository Structure

```text
EasyFile_Backend/
├── apps/
│   ├── access/           # Authentication, User profiles, OTP, Google OAuth
│   │   ├── models/       # Custom User model
│   │   ├── serializers/  # Auth & profile serializers
│   │   ├── views/        # Sign-up, login, password reset, OAuth views
│   │   └── urls.py
│   ├── activity_logs/    # Analytics & audit trails for file operations
│   │   ├── models.py     # FileToolActivityLog model with compound indexes
│   │   ├── mixins.py     # Logging mixins for API views
│   │   └── views/        # Admin analytics & log query endpoints
│   ├── common/           # Shared models, mixins, custom pagination, routers
│   │   ├── middleware.py # Origin checks & security enforcement
│   │   └── helpers.py    # File size limits, IP resolvers, utility functions
│   └── filetools/        # Core file transformation microservices
│       ├── config.py     # Supported formats, compression presets
│       ├── services/     # Pure business logic (img_to_pdf, compress, resize, etc.)
│       ├── tasks/        # Celery asynchronous jobs & cleanup cron tasks
│       ├── serializers/  # Input schemas & parameter validators
│       ├── views/        # File tool API endpoints
│       └── urls.py
├── config/               # Project configuration, settings, Celery app, WSGI
│   ├── settings/         # Base, local, and production settings
│   ├── celery.py         # Celery instance configuration
│   └── urls.py           # Root URL routing
├── docker/               # Container deployment manifests
│   └── deployment/       # Dockerfile, docker-compose (app.yml), supervisord conf
├── manage.py
├── requirements.txt      # Production dependencies
└── README.md
```

---

## 📡 API Reference

### 🧰 File Tools (`/filetools/`)

| Method | Endpoint | Description | Payload |
|---|---|---|---|
| `POST` | `/filetools/convert-img` | Convert image between formats (JPG, PNG, WEBP, BMP, TIFF, ICO) | `multipart/form-data` (`file`, `target_ext`) |
| `POST` | `/filetools/compress-img`| Compress image using quality presets or explicit quality | `multipart/form-data` (`file`, `compression_level`, `quality`) |
| `POST` | `/filetools/resize-img`  | Resize image by pixels (`px`) or percentage (`percent`) | `multipart/form-data` (`file`, `unit`, `width`, `height`) |
| `POST` | `/filetools/compress-pdf`| Compress PDF documents using Ghostscript presets | `multipart/form-data` (`file`, `compression_level`) |
| `POST` | `/filetools/img-to-pdf`  | Convert single or batch images to a compiled PDF | `multipart/form-data` (`file`) |
| `POST` | `/filetools/excel-to-pdf`| Dispatch async Excel to PDF conversion | `multipart/form-data` (`file`) |
| `GET`  | `/filetools/excel-to-pdf/<task_id>` | Poll status and download converted PDF | None |

### 🔐 Access & Authentication (`/access/`)

| Method | Endpoint | Description |
|---|---|---|
| `POST` | `/access/signup/otp/send` | Dispatch verification OTP to email |
| `POST` | `/access/signup/otp/verify` | Verify OTP and register user account |
| `POST` | `/access/login` | Authenticate with credentials and obtain session/token |
| `POST` | `/access/logout` | Revoke session and invalidate tokens |
| `GET`  | `/access/google/login` | Retrieve Google OAuth authorization URL |
| `POST` | `/access/google/exchange` | Exchange OAuth code for authenticated session |
| `GET`  | `/access/base-info` | Fetch current authenticated user profile & permissions |

### 📊 Activity & Analytics (`/activity-logs/`)

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/activity-logs/file-tool-activity/list` | Paginated listing of tool activities with filters |
| `GET` | `/activity-logs/file-tool-activity/detail/<id>` | Granular inspection of a specific activity record |

---

## ⚡ Quick Start

### Prerequisites
- Python 3.11+
- Redis (running locally on port 6379 or via Docker)
- PostgreSQL (or configure SQLite for local experiments)
- Ghostscript (required for PDF compression: `gs` / `gswin64c`)

### Local Setup

1. **Clone the repository:**
   ```bash
   git clone https://github.com/raghul-tech/EasyFile_Backend.git
   cd EasyFile_Backend
   ```

2. **Create and activate a virtual environment:**
   ```bash
   # Windows
   python -m venv venv
   .\venv\Scripts\activate

   # Linux / macOS
   python3 -m venv venv
   source venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure Environment Variables:**
   Copy the example environment configuration:
   ```bash
   cp env_example .env
   ```
   Fill in your database credentials, `DJANGO_SECRET_KEY`, and Redis URL in `.env`.

5. **Run Database Migrations:**
   ```bash
   python manage.py migrate
   ```

6. **Start the Development Server:**
   ```bash
   python manage.py runserver
   ```

7. **Start Celery Worker & Beat (in a separate terminal):**
   ```bash
   # Celery Worker
   celery -A config worker --loglevel=INFO

   # Celery Beat (Scheduler)
   celery -A config beat --loglevel=INFO
   ```

---

## 🐳 Docker Deployment

The application includes production-ready Docker and Supervisord configurations under `docker/deployment/`.

To build and run the entire stack (Django API, Redis, Celery Worker, and Celery Beat):

```bash
docker compose -f docker/deployment/app.yml up -d --build
```

---

## 🧪 Testing & Code Quality

Run the test suite using Django's test runner:
```bash
python manage.py test apps/filetools
```

Run code formatting and linting:
```bash
flake8 apps/
black --check apps/
```

---

## 📄 License

Distributed under the terms specified in the [LICENSE](LICENSE) file.

---

<p align="center">
  Crafted by <a href="https://github.com/raghul-tech">Raghul</a> • Built for speed, reliability, and clean code.
</p>
