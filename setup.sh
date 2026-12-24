#!/bin/bash

echo "=========================================="
echo "Traffic AI Platform - Setup Script"
echo "=========================================="
echo ""

# Check Python version
echo "Checking Python version..."
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "Python version: $python_version"

required_version="3.8"
if [ "$(printf '%s\n' "$required_version" "$python_version" | sort -V | head -n1)" != "$required_version" ]; then
    echo "Error: Python 3.8 or higher is required"
    exit 1
fi

echo "✓ Python version OK"
echo ""

# Create virtual environment
echo "Creating virtual environment..."
if [ ! -d "venv" ]; then
    python3 -m venv venv
    echo "✓ Virtual environment created"
else
    echo "✓ Virtual environment already exists"
fi
echo ""

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate
echo "✓ Virtual environment activated"
echo ""

# Upgrade pip
echo "Upgrading pip..."
pip install --upgrade pip
echo "✓ pip upgraded"
echo ""

# Install dependencies
echo "Installing dependencies..."
echo "This may take several minutes..."
pip install -r requirements.txt
echo "✓ Dependencies installed"
echo ""

# Create necessary directories
echo "Creating directories..."
mkdir -p ml_models
mkdir -p uploads
mkdir -p outputs
mkdir -p temp
mkdir -p logs
echo "✓ Directories created"
echo ""

# Download YOLO models
echo "Downloading YOLOv8 models..."
python3 << PYTHON
from ultralytics import YOLO
import os

models_dir = "ml_models"
os.makedirs(models_dir, exist_ok=True)

print("Downloading YOLOv8n...")
model = YOLO('yolov8n.pt')
print("✓ YOLOv8n downloaded")

print("Downloading YOLOv8s...")
model = YOLO('yolov8s.pt')
print("✓ YOLOv8s downloaded")
PYTHON
echo ""

# Create .env file if it doesn't exist
if [ ! -f ".env" ]; then
    echo "Creating .env file from template..."
    cp .env.example .env
    echo "✓ .env file created"
    echo "⚠️  Please edit .env file with your configuration"
else
    echo "✓ .env file already exists"
fi
echo ""

# Test imports
echo "Testing imports..."
python3 << PYTHON
try:
    import cv2
    import numpy
    import torch
    from ultralytics import YOLO
    import streamlit
    print("✓ All critical packages imported successfully")
except ImportError as e:
    print(f"✗ Import error: {e}")
    exit(1)
PYTHON
echo ""

echo "=========================================="
echo "Setup Complete! 🎉"
echo "=========================================="
echo ""
echo "To run the application:"
echo "  1. Activate virtual environment: source venv/bin/activate"
echo "  2. Start Streamlit: cd frontend/streamlit_app && streamlit run Home.py"
echo "  Or simply run: ./run.sh"
echo ""
echo "First time users:"
echo "  - Check the README.md for detailed usage instructions"
echo "  - Review the .env file and update settings"
echo "  - Calibrate your camera for accurate speed measurements"
echo ""
