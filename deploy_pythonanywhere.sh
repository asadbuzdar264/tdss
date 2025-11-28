#!/bin/bash
# TDSS 3.0 Deployment Script for PythonAnywhere
# Usage: ./deploy_pythonanywhere.sh

echo "=========================================="
echo "   TDSS 3.0 CLOUD DEPLOYMENT (LITE)       "
echo "=========================================="

# 1. Pull latest code
echo "[1/5] Pulling latest code..."
git pull origin main

# 2. Setup Virtual Environment
echo "[2/5] Setting up virtual environment..."
if [ ! -d "venv_lite" ]; then
    python3 -m venv venv_lite
fi
source venv_lite/bin/activate

# 3. Install Lite Dependencies
echo "[3/5] Installing optimized dependencies..."
pip install -r requirements_lite.txt

# 4. Clean up heavy artifacts
echo "[4/5] Cleaning up heavy files..."
rm -rf __pycache__
rm -rf *.log
# Optional: Remove heavy ML models if using ONNX

# 5. Start Daemon (Example for PA Task)
echo "[5/5] Setup complete."
echo ""
echo "To run as a Scheduled Task on PythonAnywhere:"
echo "Command: /home/yourusername/tdss/venv_lite/bin/python /home/yourusername/tdss/run_autonomous.py"
echo ""
echo "To run now:"
echo "python run_autonomous.py"
