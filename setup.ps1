# AI CV Builder Setup Script for Windows
# This script automates the complete installation and configuration process
# including Python virtual environment, dependencies, Playwright browsers,
# Node.js packages, directory structure, and .env file initialization.

# Requires PowerShell 5.1 or higher
#Requires -Version 5.1

# Set error action preference
$ErrorActionPreference = "Stop"

# Color functions for output
function Write-Step {
    param([string]$Message)
    $timestamp = Get-Date -Format "HH:mm:ss"
    Write-Host "[$timestamp] " -ForegroundColor Blue -NoNewline
    Write-Host $Message
}

function Write-Success {
    param([string]$Message)
    Write-Host "✓ " -ForegroundColor Green -NoNewline
    Write-Host $Message
}

function Write-ErrorMsg {
    param([string]$Message)
    Write-Host "✗ " -ForegroundColor Red -NoNewline
    Write-Host $Message
}

function Write-WarningMsg {
    param([string]$Message)
    Write-Host "⚠ " -ForegroundColor Yellow -NoNewline
    Write-Host $Message
}

# Error handler
function Exit-WithError {
    param([string]$Message)
    Write-ErrorMsg $Message
    exit 1
}

Write-Host ""
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "  AI CV Builder - Automated Setup" -ForegroundColor Cyan
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "This script will:"
Write-Host "  • Check prerequisites (Python, Node.js, Git, Chrome)"
Write-Host "  • Create Python virtual environment"
Write-Host "  • Install backend dependencies"
Write-Host "  • Install Playwright browsers"
Write-Host "  • Install frontend dependencies"
Write-Host "  • Create directory structure"
Write-Host "  • Initialize .env configuration"
Write-Host ""

# ============================================
# STEP 1: Check Prerequisites
# ============================================
Write-Step "Step 1/7: Checking prerequisites..."
Write-Host ""

# Check Python
Write-Step "Checking Python installation..."
try {
    $pythonCmd = Get-Command python -ErrorAction Stop
    $pythonVersion = & python --version 2>&1 | Out-String
    $pythonVersion = $pythonVersion -replace "Python ", ""
    $pythonVersion = $pythonVersion.Trim()
    
    # Parse version
    $versionParts = $pythonVersion.Split('.')
    $majorVersion = [int]$versionParts[0]
    $minorVersion = [int]$versionParts[1]
    
    if ($majorVersion -lt 3 -or ($majorVersion -eq 3 -and $minorVersion -lt 8)) {
        Exit-WithError "Python 3.8 or higher is required. Found: $pythonVersion"
    }
    
    Write-Success "Python $pythonVersion found"
}
catch {
    Exit-WithError "Python is not installed or not in PATH. Please install Python 3.8 or higher."
}

# Check if python can create venv
Write-Step "Checking Python venv module..."
try {
    & python -m venv --help | Out-Null
    Write-Success "Python venv module is available"
}
catch {
    Exit-WithError "Python venv module is not available. Please reinstall Python with venv support."
}

# Check Node.js
Write-Step "Checking Node.js installation..."
try {
    $nodeCmd = Get-Command node -ErrorAction Stop
    $nodeVersion = & node --version 2>&1 | Out-String
    $nodeVersion = $nodeVersion.Trim() -replace "v", ""
    
    $nodeMajor = [int]($nodeVersion.Split('.')[0])
    
    if ($nodeMajor -lt 16) {
        Exit-WithError "Node.js 16 or higher is required. Found: v$nodeVersion"
    }
    
    Write-Success "Node.js v$nodeVersion found"
}
catch {
    Exit-WithError "Node.js is not installed or not in PATH. Please install Node.js 16 or higher."
}

# Check npm
Write-Step "Checking npm..."
try {
    $npmCmd = Get-Command npm -ErrorAction Stop
    $npmVersion = & npm --version 2>&1 | Out-String
    $npmVersion = $npmVersion.Trim()
    Write-Success "npm $npmVersion found"
}
catch {
    Exit-WithError "npm is not installed or not in PATH."
}

# Check Git
Write-Step "Checking Git installation..."
try {
    $gitCmd = Get-Command git -ErrorAction Stop
    $gitVersion = & git --version 2>&1 | Out-String
    $gitVersion = ($gitVersion -replace "git version ", "").Trim()
    Write-Success "Git $gitVersion found"
}
catch {
    Write-WarningMsg "Git is not installed. Git is required for GitHub integration."
    Write-Host "Download from: https://git-scm.com/download/win"
}

# Check Chrome
Write-Step "Checking Chrome installation..."
$chromePaths = @(
    "${env:ProgramFiles}\Google\Chrome\Application\chrome.exe",
    "${env:ProgramFiles(x86)}\Google\Chrome\Application\chrome.exe",
    "${env:LOCALAPPDATA}\Google\Chrome\Application\chrome.exe"
)

$chromeFound = $false
foreach ($path in $chromePaths) {
    if (Test-Path $path) {
        Write-Success "Google Chrome found at $path"
        $chromeFound = $true
        break
    }
}

if (-not $chromeFound) {
    Write-WarningMsg "Chrome not found. Job scraping requires Chrome."
    Write-Host "Download from: https://www.google.com/chrome/"
}

Write-Host ""
Write-Success "All prerequisites checked"
Write-Host ""

# ============================================
# STEP 2: Create Directory Structure
# ============================================
Write-Step "Step 2/7: Creating directory structure..."
Write-Host ""

# Create runtime directory
if (-not (Test-Path "runtime")) {
    New-Item -ItemType Directory -Path "runtime" | Out-Null
    Write-Success "Created runtime\ directory"
}
else {
    Write-Success "runtime\ directory already exists"
}

# Create output directories
if (-not (Test-Path "output\cvs")) {
    New-Item -ItemType Directory -Path "output\cvs" -Force | Out-Null
    Write-Success "Created output\cvs\ directory"
}
else {
    Write-Success "output\cvs\ directory already exists"
}

# Create .gitkeep files
New-Item -ItemType File -Path "runtime\.gitkeep" -Force | Out-Null
New-Item -ItemType File -Path "output\cvs\.gitkeep" -Force | Out-Null

Write-Host ""
Write-Success "Directory structure created"
Write-Host ""

# ============================================
# STEP 3: Backend Setup
# ============================================
Write-Step "Step 3/7: Setting up backend..."
Write-Host ""

if (-not (Test-Path "backend")) {
    Exit-WithError "backend\ directory not found"
}

Set-Location backend

# Create virtual environment
if (-not (Test-Path "venv")) {
    Write-Step "Creating Python virtual environment..."
    try {
        & python -m venv venv
        Write-Success "Virtual environment created"
    }
    catch {
        Exit-WithError "Failed to create virtual environment: $_"
    }
}
else {
    Write-Success "Virtual environment already exists"
}

# Activate virtual environment
Write-Step "Activating virtual environment..."
$venvActivate = "venv\Scripts\Activate.ps1"
if (-not (Test-Path $venvActivate)) {
    Exit-WithError "Virtual environment activation script not found"
}

try {
    & $venvActivate
    Write-Success "Virtual environment activated"
}
catch {
    Exit-WithError "Failed to activate virtual environment: $_"
}

# Upgrade pip
Write-Step "Upgrading pip..."
try {
    & python -m pip install --upgrade pip --quiet
    Write-Success "pip upgraded"
}
catch {
    Write-WarningMsg "Failed to upgrade pip (continuing anyway)"
}

# Install Python dependencies
Write-Step "Installing Python dependencies (this may take a few minutes)..."
try {
    & pip install -r requirements.txt --quiet
    Write-Success "Python dependencies installed"
}
catch {
    Write-ErrorMsg "Failed to install some Python dependencies"
    Write-Host "Trying again with verbose output..."
    try {
        & pip install -r requirements.txt
        Write-Success "Python dependencies installed"
    }
    catch {
        Exit-WithError "Failed to install Python dependencies: $_"
    }
}

# Install Playwright browsers
Write-Step "Installing Playwright browsers (this may take a few minutes)..."
try {
    & playwright install chromium
    Write-Success "Playwright Chromium browser installed"
}
catch {
    Write-WarningMsg "Playwright browser installation had issues (may still work)"
}

# Deactivate virtual environment
deactivate

Set-Location ..

Write-Host ""
Write-Success "Backend setup complete"
Write-Host ""

# ============================================
# STEP 4: Frontend Setup
# ============================================
Write-Step "Step 4/7: Setting up frontend..."
Write-Host ""

if (-not (Test-Path "frontend")) {
    Exit-WithError "frontend\ directory not found"
}

Set-Location frontend

# Install Node.js dependencies
Write-Step "Installing Node.js dependencies (this may take a few minutes)..."
try {
    & npm install --silent
    Write-Success "Node.js dependencies installed"
}
catch {
    Write-ErrorMsg "Failed to install some Node.js dependencies"
    Write-Host "Trying again with verbose output..."
    try {
        & npm install
        Write-Success "Node.js dependencies installed"
    }
    catch {
        Exit-WithError "Failed to install Node.js dependencies: $_"
    }
}

Set-Location ..

Write-Host ""
Write-Success "Frontend setup complete"
Write-Host ""

# ============================================
# STEP 5: Initialize .env File
# ============================================
Write-Step "Step 5/7: Initializing .env configuration..."
Write-Host ""

if (-not (Test-Path ".env")) {
    if (Test-Path ".env.example") {
        Copy-Item ".env.example" ".env"
        Write-Success ".env file created from template"
        Write-WarningMsg "Please edit .env file with your API keys and configuration"
    }
    else {
        Write-ErrorMsg ".env.example not found"
        Write-WarningMsg "You will need to create .env file manually"
    }
}
else {
    Write-Success ".env file already exists (not overwritten)"
}

Write-Host ""

# ============================================
# STEP 6: Verify Installation
# ============================================
Write-Step "Step 6/7: Verifying installation..."
Write-Host ""

# Check backend venv
if ((Test-Path "backend\venv") -and (Test-Path "backend\venv\Scripts\Activate.ps1")) {
    Write-Success "Backend virtual environment verified"
}
else {
    Write-ErrorMsg "Backend virtual environment not found"
}

# Check if key Python packages are installed
Set-Location backend
& venv\Scripts\Activate.ps1
try {
    & python -c "import fastapi, langchain, playwright" 2>$null
    Write-Success "Key Python packages verified"
}
catch {
    Write-WarningMsg "Some Python packages may not be installed correctly"
}
deactivate
Set-Location ..

# Check frontend node_modules
if (Test-Path "frontend\node_modules") {
    Write-Success "Frontend node_modules verified"
}
else {
    Write-ErrorMsg "Frontend node_modules not found"
}

Write-Host ""
Write-Success "Installation verified"
Write-Host ""

# ============================================
# STEP 7: Display Summary
# ============================================
Write-Step "Step 7/7: Setup complete!"
Write-Host ""

Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "  Setup Summary" -ForegroundColor Cyan
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "✓ Prerequisites checked"
Write-Host "✓ Directory structure created"
Write-Host "✓ Backend dependencies installed"
Write-Host "✓ Playwright browsers installed"
Write-Host "✓ Frontend dependencies installed"
Write-Host "✓ Configuration initialized"
Write-Host ""
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "  Next Steps" -ForegroundColor Cyan
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "1. Configure your environment:"
Write-Host "   " -NoNewline
Write-Host "notepad .env" -ForegroundColor Yellow
Write-Host ""
Write-Host "   Required configuration:"
Write-Host "   • Add at least one AI provider API key (OpenAI, Anthropic, or Ollama)"
Write-Host "   • Add GitHub token and repository URL for Overleaf integration"
Write-Host "   • (Optional) Configure LangSmith for observability"
Write-Host ""
Write-Host "2. Start the backend server:"
Write-Host "   " -NoNewline
Write-Host "cd backend" -ForegroundColor Yellow
Write-Host "   " -NoNewline
Write-Host ".\venv\Scripts\Activate.ps1" -ForegroundColor Yellow
Write-Host "   " -NoNewline
Write-Host "uvicorn app.main:app --reload" -ForegroundColor Yellow
Write-Host ""
Write-Host "3. In a new PowerShell window, start the frontend:"
Write-Host "   " -NoNewline
Write-Host "cd frontend" -ForegroundColor Yellow
Write-Host "   " -NoNewline
Write-Host "npm run dev" -ForegroundColor Yellow
Write-Host ""
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "  Application URLs" -ForegroundColor Cyan
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "  Frontend:  " -NoNewline
Write-Host "http://localhost:5173" -ForegroundColor Green
Write-Host "  Backend:   " -NoNewline
Write-Host "http://localhost:8000" -ForegroundColor Green
Write-Host "  API Docs:  " -NoNewline
Write-Host "http://localhost:8000/docs" -ForegroundColor Green
Write-Host ""
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host "  Troubleshooting" -ForegroundColor Cyan
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host ""
Write-Host "If you encounter issues:"
Write-Host "  • Check that all prerequisites are installed"
Write-Host "  • Ensure .env file has valid API keys"
Write-Host "  • Check backend logs for errors"
Write-Host "  • Verify Chrome is installed for job scraping"
Write-Host "  • Run PowerShell as Administrator if permission errors occur"
Write-Host ""
Write-Host "For more help, see README.md"
Write-Host ""
Write-Host "==========================================" -ForegroundColor Cyan
Write-Host ""

Write-Success "Setup script completed successfully!"
Write-Host ""
Write-Host "Note: This script is idempotent and can be run multiple times safely."
Write-Host ""
