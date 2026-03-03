#!/bin/bash

# ============================================
# IRI Scanner Service Uninstaller
# ============================================
# This script removes the IRI Scanner systemd services
# Run with: sudo ./uninstall-services.sh

set -e

echo "============================================"
echo "  IRI Scanner Service Uninstaller"
echo "============================================"
echo ""

# Check if running as root
if [ "$EUID" -ne 0 ]; then
    echo "❌ Please run as root (sudo ./uninstall-services.sh)"
    exit 1
fi

echo "🛑 Stopping services..."
systemctl stop iri-scanner-backend.service 2>/dev/null || true
systemctl stop iri-scanner-frontend.service 2>/dev/null || true

echo "🔓 Disabling services..."
systemctl disable iri-scanner-backend.service 2>/dev/null || true
systemctl disable iri-scanner-frontend.service 2>/dev/null || true

echo "🗑️  Removing service files..."
rm -f /etc/systemd/system/iri-scanner-backend.service
rm -f /etc/systemd/system/iri-scanner-frontend.service

echo "🔄 Reloading systemd daemon..."
systemctl daemon-reload
systemctl reset-failed

echo ""
echo "============================================"
echo "  ✅ Services Removed Successfully!"
echo "============================================"
echo ""
echo "Note: Log files in /var/log/iri-scanner/ have been preserved."
echo "To remove logs: sudo rm -rf /var/log/iri-scanner/"
echo "============================================"
