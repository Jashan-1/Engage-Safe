#!/bin/bash

# TCPA Compliance API - Quick Start Script

echo "🎯 TCPA Compliance API - Quick Start"
echo "=================================="

# Check if virtual environment exists
if [ ! -d "venv" ]; then
    echo "📦 Creating virtual environment..."
    python3 -m venv venv
fi

# Activate virtual environment
echo "🔧 Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "📚 Installing dependencies..."
pip install -r requirements.txt

# Check installation
echo "✅ Verifying installation..."
python run.py --check-deps

echo ""
echo "🚀 Ready to start!"
echo ""
echo "Choose an option:"
echo "1. Start API server only:     python run.py"
echo "2. Start dashboard only:       python run.py --dashboard"
echo "3. Start both services:       python run.py --both"
echo "4. Start with auto-reload:     python run.py --reload"
echo ""
echo "📚 API Documentation: http://localhost:8000/docs"
echo "📊 Dashboard: http://localhost:8501"
echo "🔍 Health Check: http://localhost:8000/api/v1/health"
echo ""
echo "🔑 Demo API Keys:"
echo "   - demo_key_123 (100 req/min)"
echo "   - test_key_456 (50 req/min)"
echo "   - beta_key_789 (200 req/min)"
echo "   - prod_key_abc (1000 req/min)"
