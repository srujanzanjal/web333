#!/bin/sh
# Portable script for running CosmicFit Backend
# Compatible with: bash, ksh, zsh, dash, sh

echo "🚀 Starting CosmicFit Backend..."
echo "================================="

# Check if we are in the right directory
if [ ! -d "backend" ]; then
    echo "❌ Error: backend directory not found"
    echo "Please run this script from the project root directory"
    exit 1
fi

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "❌ Error: Python virtual environment not found."
    echo "Creating one with: python3 -m venv venv"
    python3 -m venv venv
    if [ $? -ne 0 ]; then
        echo "❌ Error: Failed to create virtual environment."
        exit 1
    fi
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Check if Python is available (prefer python3)
if command -v python3 >/dev/null 2>&1; then
    PYTHON=python3
elif command -v python >/dev/null 2>&1; then
    PYTHON=python
else
    echo "❌ Error: Python not found"
    exit 1
fi

# Install dependencies
echo "📦 Installing dependencies..."
cd backend
${PYTHON} -m pip install --upgrade pip
${PYTHON} -m pip install -r requirements.txt

# Initialize database
echo "🗄️  Initializing database..."
PYTHONPATH=. ${PYTHON} migrations/0001_init.py

# Seed database with sample data
echo "🌱 Seeding database with sample data..."
PYTHONPATH=. ${PYTHON} scripts/seed_comprehensive.py

# Start FastAPI server
echo "🔥 Starting FastAPI server..."
echo "   Backend will be available at: http://localhost:9000"
echo "   API docs will be available at: http://localhost:9000/docs"
echo "   Press Ctrl+C to stop the server"
echo ""
uvicorn app.main:app --host 0.0.0.0 --port 9000 --reload
