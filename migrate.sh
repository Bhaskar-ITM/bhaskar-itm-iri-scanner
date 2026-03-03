#!/bin/bash

# Migration Script: Switch from old main.py to new architecture
# This script helps you migrate to the new modular architecture

echo "🚀 IRI Scanner - Architecture Migration Script"
echo "=============================================="
echo ""

# Backup old main.py
echo "📦 Step 1: Backing up old main.py..."
if [ -f "backend/main.py" ]; then
    cp backend/main.py backend/main.py.backup
    echo "✅ Backup created: backend/main.py.backup"
else
    echo "⚠️  main.py not found, skipping backup"
fi

# Test new architecture imports
echo ""
echo "🔍 Step 2: Testing new architecture..."
cd backend

python3 -c "
try:
    from models import User, Report, Project
    from services import AuthService, ScanService, ReportService
    from api import auth, scans, projects
    print('✅ All imports successful!')
except Exception as e:
    print(f'❌ Import error: {e}')
    exit(1)
"

if [ $? -ne 0 ]; then
    echo "❌ Migration failed. Please check the error above."
    exit 1
fi

# Update systemd service (if exists)
echo ""
echo "🔧 Step 3: Checking systemd service..."
if [ -f "../services/iri-scanner-backend.service" ]; then
    echo "Found systemd service file"
    echo "Please manually update ExecStart to use app.py instead of main.py"
    echo "Example: ExecStart=/usr/bin/python3 /path/to/backend/app.py"
else
    echo "No systemd service found, skipping"
fi

# Test the new application
echo ""
echo "🧪 Step 4: Testing new application..."
echo "Starting app.py for 5 seconds..."
timeout 5 python3 app.py &
APP_PID=$!
sleep 2

# Check if app is running
if ps -p $APP_PID > /dev/null; then
    echo "✅ Application started successfully!"
    kill $APP_PID 2>/dev/null
else
    echo "⚠️  Application may have issues, check logs"
fi

echo ""
echo "✅ Migration Complete!"
echo ""
echo "📋 Next Steps:"
echo "1. Review ARCHITECTURE.md for the new structure"
echo "2. Update any scripts that import from main.py"
echo "3. Test all endpoints with your frontend"
echo "4. Update systemd service if needed"
echo "5. Restart the backend service"
echo ""
echo "🔄 To rollback: cp backend/main.py.backup backend/main.py"
echo ""
