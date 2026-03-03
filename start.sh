#!/bin/bash

# Start script for IRI Scanner
echo "Starting IRI Scanner Application..."

# Check if virtual environment exists
if [ ! -d "backend/venv" ]; then
    echo "Creating virtual environment..."
    cd backend
    python3 -m venv venv
    cd ..
fi

# Activate virtual environment and install backend dependencies
echo "Setting up backend..."
cd backend
source venv/bin/activate
pip install -r requirements.txt

# Run database migration to add new columns
echo "Running database migration..."
sqlite3 scanner.db < database-migration.sql 2>/dev/null || echo "Migration may have already been applied"

# Start backend server
echo "Starting backend server..."
uvicorn main:app --reload --host 0.0.0.0 --port 8000 &
BACKEND_PID=$!

cd ../frontend

# Install frontend dependencies
echo "Setting up frontend..."
npm install

# Start frontend development server
echo "Starting frontend server..."
npm run dev &
FRONTEND_PID=$!

echo ""
echo "============================================"
echo "IRI Scanner is now running!"
echo "============================================"
echo "Frontend: http://localhost:5173"
echo "Backend API: http://localhost:8000"
echo "API Documentation: http://localhost:8000/docs"
echo ""
echo "Project Types Available:"
echo "- MANUAL: Enter IPs manually"
echo "- IRI: Auto-load IRI infrastructure IPs"
echo "- INSW: Auto-load INSW network IPs"
echo ""
echo "Press Ctrl+C to stop both servers"
echo "============================================"

# Wait for Ctrl+C
trap 'echo "Stopping servers..."; kill $BACKEND_PID $FRONTEND_PID; exit' INT
wait
