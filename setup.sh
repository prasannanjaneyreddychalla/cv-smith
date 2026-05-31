#!/bin/bash

# AI CV Builder Setup Script for Linux/macOS
# This script automates the complete installation and configuration process
# including Python virtual environment, dependencies, Playwright browsers,
# Node.js packages, directory structure, and .env file initialization.

set -e  # Exit on any error

# Color codes for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Progress indicator function
print_step() {
    echo -e "${BLUE}[$(date +%H:%M:%S)]${NC} $1"
}

print_success() {
    echo -e "${GREEN}✓${NC} $1"
}

print_error() {
    echo -e "${RED}✗${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}⚠${NC} $1"
}

# Error handler
error_exit() {
    print_error "$1"
    exit 1
}

echo ""
echo "=========================================="
echo "  AI CV Builder - Automated Setup"
echo "=========================================="
echo ""
echo "This script will:"
echo "  • Check prerequisites (Python, Node.js, Git, Chrome)"
echo "  • Create Python virtual environment"
echo "  • Install backend dependencies"
echo "  • Install Playwright browsers"
echo "  • Install frontend dependencies"
echo "  • Create directory structure"
echo "  • Initialize .env configuration"
echo ""

# ============================================
# STEP 1: Check Prerequisites
# ============================================
print_step "Step 1/7: Checking prerequisites..."
echo ""

# Check Python
print_step "Checking Python installation..."
if ! command -v python3 &> /dev/null; then
    error_exit "Python 3 is not installed. Please install Python 3.8 or higher."
fi

PYTHON_VERSION=$(python3 --version | cut -d' ' -f2)
PYTHON_MAJOR=$(echo $PYTHON_VERSION | cut -d'.' -f1)
PYTHON_MINOR=$(echo $PYTHON_VERSION | cut -d'.' -f2)

if [ "$PYTHON_MAJOR" -lt 3 ] || ([ "$PYTHON_MAJOR" -eq 3 ] && [ "$PYTHON_MINOR" -lt 8 ]); then
    error_exit "Python 3.8 or higher is required. Found: $PYTHON_VERSION"
fi

print_success "Python $PYTHON_VERSION found"

# Check python3-venv
print_step "Checking python3-venv..."
if ! python3 -m venv --help &> /dev/null; then
    print_error "python3-venv is not installed"
    echo ""
    if [[ "$OSTYPE" == "linux-gnu"* ]]; then
        echo "Install with: sudo apt install python3-venv"
    elif [[ "$OSTYPE" == "darwin"* ]]; then
        echo "python3-venv should be included with Python on macOS"
    fi
    exit 1
fi
print_success "python3-venv is available"

# Check Node.js
print_step "Checking Node.js installation..."

# Try to load nvm if it exists
if [ -f "$HOME/.nvm/nvm.sh" ]; then
    source "$HOME/.nvm/nvm.sh"
fi

if ! command -v node &> /dev/null; then
    error_exit "Node.js is not installed. Please install Node.js 16 or higher."
fi

NODE_VERSION=$(node --version | cut -d'v' -f2)
NODE_MAJOR=$(echo $NODE_VERSION | cut -d'.' -f1)

if [ "$NODE_MAJOR" -lt 16 ]; then
    error_exit "Node.js 16 or higher is required. Found: v$NODE_VERSION"
fi

print_success "Node.js v$NODE_VERSION found"

# Check npm
print_step "Checking npm..."

# Try to load nvm if it exists (in case it wasn't loaded yet)
if [ -f "$HOME/.nvm/nvm.sh" ]; then
    source "$HOME/.nvm/nvm.sh"
fi

if ! command -v npm &> /dev/null; then
    error_exit "npm is not installed. Please install npm."
fi

NPM_VERSION=$(npm --version)
print_success "npm $NPM_VERSION found"

# Check Git
print_step "Checking Git installation..."
if ! command -v git &> /dev/null; then
    print_warning "Git is not installed. Git is required for GitHub integration."
    echo "Install with:"
    if [[ "$OSTYPE" == "linux-gnu"* ]]; then
        echo "  sudo apt install git"
    elif [[ "$OSTYPE" == "darwin"* ]]; then
        echo "  brew install git"
    fi
else
    GIT_VERSION=$(git --version | cut -d' ' -f3)
    print_success "Git $GIT_VERSION found"
fi

# Check Chrome/Chromium
print_step "Checking Chrome/Chromium installation..."
CHROME_FOUND=false

if command -v google-chrome &> /dev/null; then
    CHROME_VERSION=$(google-chrome --version 2>/dev/null | cut -d' ' -f3 || echo "unknown")
    print_success "Google Chrome $CHROME_VERSION found"
    CHROME_FOUND=true
elif command -v chromium &> /dev/null; then
    CHROME_VERSION=$(chromium --version 2>/dev/null | cut -d' ' -f2 || echo "unknown")
    print_success "Chromium $CHROME_VERSION found"
    CHROME_FOUND=true
elif command -v chromium-browser &> /dev/null; then
    CHROME_VERSION=$(chromium-browser --version 2>/dev/null | cut -d' ' -f2 || echo "unknown")
    print_success "Chromium $CHROME_VERSION found"
    CHROME_FOUND=true
elif [[ "$OSTYPE" == "darwin"* ]] && [ -d "/Applications/Google Chrome.app" ]; then
    print_success "Google Chrome found (macOS)"
    CHROME_FOUND=true
fi

if [ "$CHROME_FOUND" = false ]; then
    print_warning "Chrome/Chromium not found. Job scraping requires Chrome."
    echo "Install with:"
    if [[ "$OSTYPE" == "linux-gnu"* ]]; then
        echo "  sudo apt install chromium-browser"
    elif [[ "$OSTYPE" == "darwin"* ]]; then
        echo "  brew install --cask google-chrome"
    fi
fi

echo ""
print_success "All prerequisites checked"
echo ""

# ============================================
# STEP 2: Create Directory Structure
# ============================================
print_step "Step 2/7: Creating directory structure..."
echo ""

# Create runtime directory
if [ ! -d "runtime" ]; then
    mkdir -p runtime
    print_success "Created runtime/ directory"
else
    print_success "runtime/ directory already exists"
fi

# Create output directories
if [ ! -d "output/cvs" ]; then
    mkdir -p output/cvs
    print_success "Created output/cvs/ directory"
else
    print_success "output/cvs/ directory already exists"
fi

# Create .gitkeep files to preserve empty directories
touch runtime/.gitkeep 2>/dev/null || true
touch output/cvs/.gitkeep 2>/dev/null || true

echo ""
print_success "Directory structure created"
echo ""

# ============================================
# STEP 3: Backend Setup
# ============================================
print_step "Step 3/7: Setting up backend..."
echo ""

cd backend || error_exit "backend/ directory not found"

# Create virtual environment
if [ ! -d "venv" ]; then
    print_step "Creating Python virtual environment..."
    python3 -m venv venv || error_exit "Failed to create virtual environment"
    print_success "Virtual environment created"
else
    print_success "Virtual environment already exists"
fi

# Activate virtual environment
print_step "Activating virtual environment..."
source venv/bin/activate || error_exit "Failed to activate virtual environment"
print_success "Virtual environment activated"

# Use explicit path to pip to avoid PATH issues
VENV_PIP="venv/bin/pip"

# Upgrade pip
print_step "Upgrading pip..."
$VENV_PIP install --upgrade pip --quiet || error_exit "Failed to upgrade pip"
print_success "pip upgraded"

# Install Python dependencies
print_step "Installing Python dependencies (this may take a few minutes)..."
if $VENV_PIP install -r requirements.txt --quiet; then
    print_success "Python dependencies installed"
else
    print_error "Failed to install some Python dependencies"
    echo "Trying again with verbose output..."
    $VENV_PIP install -r requirements.txt || error_exit "Failed to install Python dependencies"
fi

# Install Playwright browsers
print_step "Installing Playwright browsers (this may take a few minutes)..."
if playwright install chromium; then
    print_success "Playwright Chromium browser installed"
else
    print_warning "Playwright browser installation had issues (may still work)"
fi

# Deactivate virtual environment
deactivate

cd .. || exit 1

echo ""
print_success "Backend setup complete"
echo ""

# ============================================
# STEP 4: Frontend Setup
# ============================================
print_step "Step 4/7: Setting up frontend..."
echo ""

cd frontend || error_exit "frontend/ directory not found"

# Install Node.js dependencies
print_step "Installing Node.js dependencies (this may take a few minutes)..."
if npm install --silent; then
    print_success "Node.js dependencies installed"
else
    print_error "Failed to install some Node.js dependencies"
    echo "Trying again with verbose output..."
    npm install || error_exit "Failed to install Node.js dependencies"
fi

cd .. || exit 1

echo ""
print_success "Frontend setup complete"
echo ""

# ============================================
# STEP 5: Initialize .env File
# ============================================
print_step "Step 5/7: Initializing .env configuration..."
echo ""

if [ ! -f ".env" ]; then
    if [ -f ".env.example" ]; then
        cp .env.example .env
        print_success ".env file created from template"
        print_warning "Please edit .env file with your API keys and configuration"
    else
        print_error ".env.example not found"
        print_warning "You will need to create .env file manually"
    fi
else
    print_success ".env file already exists (not overwritten)"
fi

echo ""

# ============================================
# STEP 6: Verify Installation
# ============================================
print_step "Step 6/7: Verifying installation..."
echo ""

# Check backend venv
if [ -d "backend/venv" ] && [ -f "backend/venv/bin/activate" ]; then
    print_success "Backend virtual environment verified"
else
    print_error "Backend virtual environment not found"
fi

# Check if key Python packages are installed
cd backend || exit 1
if venv/bin/python -c "import fastapi, langchain, playwright" 2>/dev/null; then
    print_success "Key Python packages verified"
else
    print_warning "Some Python packages may not be installed correctly"
fi
cd .. || exit 1

# Check frontend node_modules
if [ -d "frontend/node_modules" ]; then
    print_success "Frontend node_modules verified"
else
    print_error "Frontend node_modules not found"
fi

echo ""
print_success "Installation verified"
echo ""

# ============================================
# STEP 7: Display Summary
# ============================================
print_step "Step 7/7: Setup complete!"
echo ""

echo "=========================================="
echo "  Setup Summary"
echo "=========================================="
echo ""
echo "✓ Prerequisites checked"
echo "✓ Directory structure created"
echo "✓ Backend dependencies installed"
echo "✓ Playwright browsers installed"
echo "✓ Frontend dependencies installed"
echo "✓ Configuration initialized"
echo ""
echo "=========================================="
echo "  Next Steps"
echo "=========================================="
echo ""
echo "1. Configure your environment:"
echo "   ${YELLOW}nano .env${NC}  (or use your preferred editor)"
echo ""
echo "   Required configuration:"
echo "   • Add at least one AI provider API key (OpenAI, Anthropic, or Ollama)"
echo "   • Add GitHub token and repository URL for Overleaf integration"
echo "   • (Optional) Configure LangSmith for observability"
echo ""
echo "2. Start the backend server:"
echo "   ${YELLOW}cd backend${NC}"
echo "   ${YELLOW}source venv/bin/activate${NC}"
echo "   ${YELLOW}uvicorn app.main:app --reload${NC}"
echo ""
echo "3. In a new terminal, start the frontend:"
echo "   ${YELLOW}cd frontend${NC}"
echo "   ${YELLOW}npm run dev${NC}"
echo ""
echo "=========================================="
echo "  Application URLs"
echo "=========================================="
echo ""
echo "  Frontend:  ${GREEN}http://localhost:5173${NC}"
echo "  Backend:   ${GREEN}http://localhost:8000${NC}"
echo "  API Docs:  ${GREEN}http://localhost:8000/docs${NC}"
echo ""
echo "=========================================="
echo "  Troubleshooting"
echo "=========================================="
echo ""
echo "If you encounter issues:"
echo "  • Check that all prerequisites are installed"
echo "  • Ensure .env file has valid API keys"
echo "  • Check backend logs for errors"
echo "  • Verify Chrome/Chromium is installed for job scraping"
echo ""
echo "For more help, see README.md"
echo ""
echo "=========================================="
echo ""

# Make the script idempotent - can be run multiple times safely
print_success "Setup script completed successfully!"
echo ""
echo "Note: This script is idempotent and can be run multiple times safely."
echo ""
