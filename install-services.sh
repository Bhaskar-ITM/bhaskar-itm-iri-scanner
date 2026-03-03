#!/bin/bash

# ============================================
# IRI Scanner Service Installer
# ============================================
# This script installs the IRI Scanner as a systemd service
# Run with: sudo ./install-services.sh

set -e

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
SERVICE_DIR="$SCRIPT_DIR/services"
LOG_DIR="/var/log/iri-scanner"

echo "============================================"
echo "  IRI Scanner Service Installer"
echo "============================================"
echo ""

# Check if running as root
if [ "$EUID" -ne 0 ]; then
    echo "❌ Please run as root (sudo ./install-services.sh)"
    exit 1
fi

# Create log directory
echo "📁 Creating log directory..."
mkdir -p "$LOG_DIR"
chown kali_linux:kali_linux "$LOG_DIR"

# Ensure backend virtual environment and dependencies are ready
echo "🐍 Setting up Python virtual environment..."
if [ ! -d "$SCRIPT_DIR/backend/venv" ]; then
    cd "$SCRIPT_DIR/backend"
    python3 -m venv venv
    source venv/bin/activate
    pip install -r requirements.txt
    deactivate
    cd "$SCRIPT_DIR"
else
    echo "   Virtual environment already exists."
fi

# Add python-docx dependency for X3.py report generation
echo "📦 Installing additional Python dependencies..."
cd "$SCRIPT_DIR/backend"
source venv/bin/activate
pip install python-docx rich 2>/dev/null || true
deactivate
cd "$SCRIPT_DIR"

# Ensure frontend dependencies and build
echo "⚛️  Setting up frontend..."
cd "$SCRIPT_DIR/frontend"
if [ ! -d "node_modules" ]; then
    npm install
fi

# Build production version
echo "🔨 Building frontend for production..."
npm run build

cd "$SCRIPT_DIR"

# Copy service files to systemd
echo "📋 Installing systemd service files..."
cp "$SERVICE_DIR/iri-scanner-backend.service" /etc/systemd/system/
cp "$SERVICE_DIR/iri-scanner-frontend.service" /etc/systemd/system/

# Reload systemd
echo "🔄 Reloading systemd daemon..."
systemctl daemon-reload

# Enable services to start on boot
echo "🚀 Enabling services to start on boot..."
systemctl enable iri-scanner-backend.service
systemctl enable iri-scanner-frontend.service

# Start services
echo "▶️  Starting services..."
systemctl start iri-scanner-backend.service
sleep 2
systemctl start iri-scanner-frontend.service

echo ""
echo "============================================"
echo "  ✅ Installation Complete!"
echo "============================================"
echo ""
echo "Services are now running:"
echo "  • Backend API:  http://localhost:8000"
echo "  • Frontend:     http://localhost:5173"
echo "  • API Docs:     http://localhost:8000/docs"
echo ""
echo "Service Management Commands:"
echo "  Start:   sudo systemctl start iri-scanner-backend iri-scanner-frontend"
echo "  Stop:    sudo systemctl stop iri-scanner-backend iri-scanner-frontend"
echo "  Restart: sudo systemctl restart iri-scanner-backend iri-scanner-frontend"
echo "  Status:  sudo systemctl status iri-scanner-backend iri-scanner-frontend"
echo ""
echo "View Logs:"
echo "  Backend:  sudo tail -f /var/log/iri-scanner/backend.log"
echo "  Frontend: sudo tail -f /var/log/iri-scanner/frontend.log"
echo "============================================"
