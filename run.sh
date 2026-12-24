#!/bin/bash

echo "Starting Traffic AI Platform..."
echo ""

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "Virtual environment not found!"
    echo "Please run ./setup.sh first"
    exit 1
fi

# Activate virtual environment
source venv/bin/activate

# Navigate to frontend
cd frontend/streamlit_app

# Start Streamlit
echo "Launching Streamlit dashboard..."
echo "Access the application at: http://localhost:8501"
echo ""
streamlit run Home.py
