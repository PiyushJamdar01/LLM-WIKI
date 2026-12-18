# Project Overview: SvasthaAI

SvasthaAI is a professional-grade, AI-powered healthcare ecosystem designed to provide intelligent health monitoring, AI-driven diagnostics, and personalized wellness guidance. Developed with a "Senior Developer" mindset, the platform emphasizes modular architecture and high-fidelity UI/UX to bridge the gap between users and actionable medical insights. It acts as a proactive health companion that analyzes vitals, predicts risks, and provides a gamified environment for wellness improvement.

## Core Objectives
- Democratize high-quality health monitoring using advanced machine learning.
- Provide intelligent health monitoring and diagnostics.
- Offer personalized wellness guidance.

## Technology Stack

### Frontend
- **Framework**: React 18 with Vite.
- **Styling**: TailwindCSS and Shadcn UI.
- **Animations**: Framer Motion and GSAP.
- **Design Philosophy**: Glassmorphism, dark-mode first, and curated HSL color palettes.

### Backend
- **Framework**: FastAPI (utilizing asynchronous I/O).
- **Languages**: Python, TypeScript, SQL, and Shell.

### AI & Machine Learning
- **Deep Learning**: TensorFlow and Keras for organ-specific health analysis.
- **Predictive Modeling**: Scikit-learn for multi-condition risk assessment (Diabetes, Anemia, Hypertension).
- **Computer Vision**: OpenCV and DeepFace for facial biometric analysis and emotion-driven wellness tracking.
- **RAG (Retrieval-Augmented Generation)**: Groq API (Llama-3/Mixtral) for context-aware medical chatbots.
- **Document Processing**: OCR and parsing for medical prescriptions and lab reports.

### Infrastructure
- **Containerization**: Docker orchestration.
- **Reverse Proxy**: Nginx.
- **CI/CD**: Structured for automated testing and deployment pipelines.

## Project Structure
- `backend/`: Python FastAPI core, including AI logic (`ai/`), API routes/schemas (`app/`), and storage (`storage/` for SQLite and media).
- `frontend/`: React source code (`src/`) and static assets (`public/`).
- `data/`: Curated CSV/JSON datasets for ML training.
- `docs/`: Technical documentation and architecture reports.
- `infra/`: Docker, Nginx, and deployment configurations.
- `scripts/`: Management tools for DB migration and model training.

## Key Implementation Techniques
- **Hybrid RAG Pipeline**: Combines local medical knowledge bases with LLMs for verified medical information.
- **Multi-Organ Training**: Parallel training architectures for specialized health metrics.
- **Asynchronous Task Processing**: Background loading of heavy ML models to maintain UI responsiveness.
- **Security-First Design**: Environment-based configuration, secure JWT authentication, and PII redaction.

## Deployment Challenges
Deploying SvasthaAI to cloud environments (AWS/GCP) involves several constraints:
- **Image Size**: TensorFlow and DeepFace create container images several gigabytes in size, which can hit CI/CD storage and timeout limits.
- **Compute Requirements**: Standard free-tiers (e.g., AWS `t2.micro`) are incapable of running the stack. DeepFace models alone require ~2GB RAM; `t3.medium` (4GB+ RAM) or higher is required to avoid OOM kills.
- **Hardware**: Real-time inference ideally requires GPU support (CUDA).
- **OS Dependencies**: Specific system libraries (`libGL`, `libsm6`) are required for OpenCV and DeepFace to avoid runtime crashes.

## Sources
- `readme.md`
