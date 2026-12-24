# Deployment Guide

## Local Deployment

### Prerequisites
- Python 3.8+
- pip
- (Optional) NVIDIA GPU with CUDA

### Steps
```bash
./setup.sh
./run.sh
```

## Docker Deployment

### Build and Run
```bash
docker-compose up -d
```

### GPU Support
Add to docker-compose.yml:
```yaml
runtime: nvidia
environment:
  - GPU_ENABLED=true
```

## Cloud Deployment

### AWS EC2
1. Launch EC2 instance (g4dn.xlarge for GPU)
2. Install Docker
3. Clone repository
4. Run with docker-compose

### Google Cloud
```bash
# Create VM with GPU
gcloud compute instances create traffic-ai \
  --machine-type=n1-standard-4 \
  --accelerator=type=nvidia-tesla-t4,count=1

# Deploy application
```

### Azure
Use Container Instances or App Service

## Production Checklist

- [ ] Configure .env properly
- [ ] Set up SSL/TLS
- [ ] Configure firewall
- [ ] Set up monitoring
- [ ] Configure backups
- [ ] Enable authentication
- [ ] Set up logging
