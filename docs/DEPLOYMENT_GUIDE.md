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
EOF

cat > /home/claude/traffic-ai-platform/docs/USER_MANUAL.md << 'EOF'
# User Manual

## Getting Started

### Installation
Run `./setup.sh` to install all dependencies.

### First Launch
Run `./run.sh` to start the application.

## Module Guides

### Vehicle Analytics
1. Upload traffic video
2. Configure speed limit
3. Click "Process Video"
4. Download results

### ANPR
1. Upload image with vehicles
2. Select OCR backend
3. Add blacklist plates (optional)
4. Click "Detect Plates"

### Traffic Signs
1. Upload road image
2. Adjust confidence
3. Click "Detect Signs"

## Tips & Tricks

### For Better Accuracy
- Use high-resolution videos
- Ensure good lighting
- Calibrate camera properly

### Performance Optimization
- Use GPU if available
- Reduce video resolution
- Process shorter clips

## Troubleshooting

See INSTALLATION_GUIDE.md for common issues.
