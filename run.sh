#!/bin/bash
# PharmaBudget AI — Quick Start
set -e
cd "$(dirname "$0")"

echo "💊 PharmaBudget AI — OMC + CrewAI"
echo "=================================="

# 1. Virtual environment
if [ ! -d ".venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv .venv
fi

# 2. Install dependencies
echo "📦 Installing dependencies..."
.venv/bin/pip install -q -r requirements.txt

# 3. Environment
if [ ! -f ".env" ]; then
    cp .env.example .env
    echo "⚠️  Created .env — add ANTHROPIC_API_KEY for live AI analysis (demo mode works without it)"
fi
export $(grep -v '^#' .env | xargs) 2>/dev/null || true

# 4. Start backend
echo "🚀 Starting FastAPI backend on :8000..."
DATABASE_URL="sqlite:///./data/pharma_budget.db" .venv/bin/python3 -m uvicorn backend.main:app \
    --host 0.0.0.0 --port 8000 --reload &
BACKEND_PID=$!
sleep 3

# 5. Seed demo data
echo "🌱 Loading demo data..."
curl -s -X POST http://localhost:8000/api/seed > /dev/null && echo "   ✓ Demo data loaded"

# 6. Start frontend
echo "🎨 Starting Streamlit frontend on :8501..."
PYTHONPATH="$(pwd)/frontend" .venv/bin/streamlit run frontend/app.py \
    --server.port 8501 --server.headless true &
FRONTEND_PID=$!

echo ""
echo "✅ PharmaBudget AI is running!"
echo "   Backend API:  http://localhost:8000"
echo "   API Docs:     http://localhost:8000/docs"
echo "   Dashboard:    http://localhost:8501"
echo ""
echo "Press Ctrl+C to stop."

# Open browser
sleep 2 && open http://localhost:8501 2>/dev/null || true

# Wait
wait $BACKEND_PID $FRONTEND_PID
