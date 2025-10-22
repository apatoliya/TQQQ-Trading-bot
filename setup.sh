#!/bin/bash

# TQQQ Trading Bot Setup Script

echo "======================================"
echo "TQQQ Trading Bot - Setup"
echo "======================================"
echo ""

# Check Python version
echo "Checking Python version..."
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "Found Python $python_version"

# Create virtual environment
echo ""
echo "Creating virtual environment..."
python3 -m venv venv

# Activate virtual environment
echo "Activating virtual environment..."
source venv/bin/activate

# Upgrade pip
echo ""
echo "Upgrading pip..."
pip install --upgrade pip

# Install dependencies
echo ""
echo "Installing dependencies..."
pip install -r requirements.txt

# Create configuration files
echo ""
echo "Setting up configuration..."

if [ ! -f config.yaml ]; then
    cp config.example.yaml config.yaml
    echo "✓ Created config.yaml (please edit with your settings)"
else
    echo "✓ config.yaml already exists"
fi

if [ ! -f .env ]; then
    cp .env.example .env
    echo "✓ Created .env (please edit with your credentials)"
else
    echo "✓ .env already exists"
fi

# Create necessary directories
echo ""
echo "Creating directories..."
mkdir -p logs
mkdir -p data
echo "✓ Created logs/ and data/ directories"

# Display next steps
echo ""
echo "======================================"
echo "Setup Complete!"
echo "======================================"
echo ""
echo "Next steps:"
echo "1. Edit config.yaml with your strategy settings"
echo "2. Edit .env with your broker credentials (if using live trading)"
echo "3. Run paper trading test:"
echo "   source venv/bin/activate"
echo "   python -m src.main --mode paper"
echo ""
echo "See QUICKSTART.md for detailed instructions"
echo ""
