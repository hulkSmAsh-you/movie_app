#!/bin/bash

# MovieRecommender Setup Script
# This script helps you set up the application quickly

echo "==================================="
echo "🎬 MovieRecommender Setup"
echo "==================================="
echo ""

# Check Python
if ! command -v python3 &> /dev/null; then
    echo "Error: Python 3 is not installed!"
    exit 1
fi

echo "✓ Python 3 found: $(python3 --version)"
echo ""

# Create virtual environment
echo "Creating virtual environment..."
python3 -m venv venv

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
pip install -r requirements.txt

# Create .env file if it doesn't exist
if [ ! -f .env ]; then
    echo "Creating .env file..."
    cp .env.example .env
    echo ""
    echo "⚠️  IMPORTANT: Edit .env and add your TMDB API key!"
    echo "   Get a free key from: https://www.themoviedb.org/settings/api"
    echo ""
fi

# Initialize database
echo "Initializing database..."
python3 -c "from app import app, db; app.app_context().push(); db.create_all(); print('✓ Database created!')"

echo ""
echo "==================================="
echo "✓ Setup Complete!"
echo "==================================="
echo ""
echo "Next steps:"
echo "1. Edit .env and add your TMDB API key"
echo "2. Run: python app.py"
echo "3. Open http://localhost:5000 in your browser"
echo ""
