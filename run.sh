#!/bin/bash
# Startup script for Resume Builder

# Check for virtual environment
if [ -d ".venv" ]; then
    source .venv/bin/activate
elif [ -d "venv" ]; then
    source venv/bin/activate
fi

# Kill any existing processes on ports 8000 (backend) and 8501 (frontend)
fuser -k 8000/tcp 2>/dev/null
fuser -k 8501/tcp 2>/dev/null

echo "Starting Resume Builder..."

# Start Backend
echo "Starting FastAPI Backend on port 8000..."
python3 -m uvicorn backend.app.main:app --host 0.0.0.0 --port 8000 --reload &
BACKEND_PID=$!

# Wait for backend to be ready (naive sleep)
sleep 2

# Start Frontend
echo "Starting Streamlit Frontend on port 8501..."
python3 -m streamlit run frontend/app.py --server.port 8501 --server.address 0.0.0.0 &
FRONTEND_PID=$!

echo "Both services are running!"
echo "Backend: http://localhost:8000/docs"
echo "Frontend: http://localhost:8501"

# Wait for processes
wait $BACKEND_PID $FRONTEND_PID
