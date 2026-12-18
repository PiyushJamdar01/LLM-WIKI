# Deployment & Infrastructure

This page provides the technical guidelines for deploying the SvasthaAI ecosystem using Docker on AWS EC2.

## Infrastructure Requirements

### EC2 Instance Setup
- **OS**: Ubuntu 22.04 LTS.
- **Instance Type**: `t3.medium` or higher. A minimum of 4GB RAM is recommended for ML models; standard free-tiers (like `t2.micro`) are incapable of running this stack as loading DeepFace models alone consumes ~2GB of RAM.
- **Security Group**: Open ports `80` (HTTP) and `22` (SSH).

## Deployment Workflow (Docker)

The project uses Docker orchestration to ensure consistency between environments.

### 1. Image Preparation (Local Machine)
Build the production image and push it to Docker Hub:
```bash
# Navigate to the project root
cd Svastha-AI

# Build the production image
docker build -t joshi343/svastha-ai:latest -f infra/Dockerfile .

# Push the image to Docker Hub
docker push joshi343/svastha-ai:latest
```

### 2. Docker Installation on EC2
Connect to the instance via SSH and run:
```bash
sudo apt-get update
sudo apt-get install -y docker.io docker-compose
sudo systemctl start docker
sudo systemctl enable docker
# Add your user to the docker group to run without sudo
sudo usermod -aG docker $USER
# Logout and login again for group changes to take effect
```

### 3. Application Execution
1. Create a project directory on the EC2 instance:
   ```bash
   mkdir svastha-ai && cd svastha-ai
   ```
2. Create a `.env` file to manage secrets:
   ```bash
   echo "GROQ_API_KEY=your_actual_key_here" > .env
   ```
3. Copy the `infra/docker-compose.yml` from the local machine to the EC2 folder.
4. Deploy using the orchestration file:
   ```bash
   docker-compose up -d
   ```

## Deployment File Reference
The following files in the `infra/` directory govern the deployment:
- `infra/Dockerfile`: Multi-stage build for frontend and backend.
- `infra/docker-compose.yml`: Docker orchestration.
- `infra/nginx.conf`: Nginx configuration for reverse proxy.
- `infra/start.sh`: Container entrypoint script.

## Deployment Challenges
- **Image Size**: The inclusion of TensorFlow and DeepFace results in a container image several gigabytes in size, which may hit storage and timeout limits on standard CI/CD runners.
- **Compute Intensity**: High RAM requirements to avoid OOM (Out-of-Memory) kills.
- **Hardware Acceleration**: Real-time inference ideally requires GPU support (CUDA).
- **OS Dependencies**: Specific system-level libraries (`libGL`, `libsm6`) must be managed within Docker to prevent runtime crashes for DeepFace and OpenCV.

## Sources
- `docs/DEPLOYMENT.md`
- `readme.md`
