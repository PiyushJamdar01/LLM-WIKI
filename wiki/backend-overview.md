# Backend Overview

SvasthaAI is an AI-driven futuristic healthcare ecosystem designed as a "Health OS," integrating advanced computer vision, deep learning, and large language models to provide intelligent health monitoring, AI-driven diagnostics, and personalized wellness guidance.

## Architecture

The backend is built with **FastAPI** leveraging asynchronous I/O for high-throughput API handling and follows a modular architecture designed for scalability and maintainability.

### Project Structure

```text
backend/
├── app/                # Core Application Logic
│   ├── api/            # API Route Handlers
│   ├── core/           # Configuration & Security
│   ├── db/             # Database Models & Connectivity
│   ├── schemas/        # Pydantic Data Models (DTOs)
│   └── services/       # Business Logic & AI Integrations
├── ai/                 # Machine Learning & AI Assets
│   ├── models/         # Model Architectures
│   ├── training/       # Training Scripts
│   └── preprocessors/  # Data Pipeline Utilities
├── data/               # Static Datasets (CSV/JSON)
├── docs/               # System Documentation & Reports
├── scripts/            # Operational & Maintenance Scripts
└── storage/            # Local Storage (DB & Uploads)
```

## Technology Stack

### Artificial Intelligence & Machine Learning
- **Computer Vision**: PyTorch/Torchvision (Organ Pathology Detection) and OpenCV.
- **Facial Analytics**: DeepFace and FER (Stress Index & Emotion) for biometric analysis and wellness tracking.
- **OCR**: python-doctr (Document Intelligence) for automated analysis of medical prescriptions and lab reports.
- **LLM**: Groq Llama-3 (Medical RAG) via LangChain for context-aware responses.
- **Tabular Data**: Scikit-learn for multi-condition clinical risk assessment (Diabetes, Anemia, Hypertension).
- **General AI/ML**: TensorFlow and Keras for organ-specific health analysis, and HuggingFace.

### Backend Infrastructure
- **Framework**: FastAPI (Async Performance).
- **Database**: SQLAlchemy (supporting SQLite/PostgreSQL).
- **Security**: JWT and BCrypt.
- **Reporting**: ReportLab (PDF Generation).

## Setup and Installation

1. **Environment Configuration**: Copy `.env.aws.example` to `.env` and provide the required keys:
   `cp .env.aws.example .env`
2. **Dependency Installation**: Run `pip install -r requirements.txt`.
3. **Execution**: Start the application using:
   `uvicorn app.main:app --reload --port 8002`

## Maintenance

The system includes specific scripts for operational tasks:
- `python scripts/seed_schemes.py`: Seeds disability schemes into the database.
- `python scripts/reset_auth.py`: Resets administrator credentials.
- `python scripts/inspect_db.py`: Inspects the database schema.

## Deployment Considerations

The AI stack is resource-intensive, presenting several challenges for cloud deployment (e.g., AWS or GCP):

- **Compute Intensity**: Libraries like **TensorFlow** and **DeepFace** require a minimum of 4GB RAM. Standard AWS Free Tier (t2.micro) instances are insufficient, as loading DeepFace models alone can consume ~2GB of RAM, leading to Out-of-Memory (OOM) kills. A `t3.medium` (4GB+ RAM) is recommended.
- **Image Size**: The inclusion of heavyweight AI libraries creates container images several gigabytes in size, which can hit storage and timeout limits on standard CI/CD runners.
- **Hardware Acceleration**: Real-time inference ideally requires GPU support (CUDA).
- **OS Dependencies**: DeepFace and OpenCV require specific system-level libraries (such as `libGL` and `libsm6`) to be managed within the Docker environment.

**Implemented Solutions**:
- **Lazy Loading**: Models are loaded into memory only when invoked.
- **Unified Storage**: A centralized `storage/` directory is used to facilitate volume persistence in containerized environments.

## Sources
- `docs/README.md`
- `readme.md`
