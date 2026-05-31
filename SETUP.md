# Setup Guide

## Prerequisites

- Python 3.10 or higher
- Node.js 18 or higher
- Git
- Chrome or Chromium browser

## Automated Setup

The easiest way to set up the project:

```bash
./setup.sh
```

This script will:
- Check prerequisites
- Create Python virtual environment
- Install backend dependencies
- Install Playwright browsers
- Install frontend dependencies
- Create directory structure
- Initialize `.env` configuration

### Windows Users

Use PowerShell:

```powershell
.\setup.ps1
```

## Manual Setup

If you prefer manual setup or the script fails:

### 1. Backend Setup

```bash
cd backend

# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate  # Linux/macOS
# OR
venv\Scripts\activate  # Windows

# Install dependencies
pip install -r requirements.txt

# Install Playwright browsers
playwright install chromium
```

### 2. Frontend Setup

```bash
cd frontend

# Install dependencies
npm install
```

### 3. Configuration

Create `.env` file in project root:

```bash
cp .env.example .env
```

Edit `.env` and configure:

#### Required: AI Provider (choose one)

**Option 1: OpenAI**
```bash
OPENAI_API_KEY=sk-your_key_here
```

**Option 2: Custom Endpoint (e.g., university endpoint)**
```bash
CUSTOM_ENDPOINT_URL=https://your-endpoint.edu/v1
CUSTOM_ENDPOINT_API_KEY=your_key_here
```

**Option 3: Ollama (local)**
```bash
# No configuration needed, just run: ollama serve
```

#### Optional: GitHub Integration

```bash
GITHUB_TOKEN=ghp_your_token_here
GITHUB_REPO_URL=https://github.com/username/cv-repo
GITHUB_BRANCH=main
```

To get a GitHub token:
1. Go to GitHub Settings → Developer settings → Personal access tokens
2. Generate new token with `repo` scope
3. Copy and paste into `.env`

#### Optional: LangSmith Tracing

```bash
LANGCHAIN_TRACING_V2=true
LANGCHAIN_API_KEY=ls_your_key_here
LANGCHAIN_PROJECT=ai-cv-builder
```

## Verification

### Test Backend

```bash
cd backend
source venv/bin/activate
uvicorn app.main:app --reload
```

Should see:
```
✓ AI CV Builder API started
INFO: Application startup complete.
```

Access: http://127.0.0.1:8000

### Test Frontend

```bash
cd frontend
npm run dev
```

Should see:
```
VITE v5.4.21 ready in XXX ms
➜ Local: http://localhost:5173/
```

### Test API

```bash
./test_api.sh
```

Should show:
```
✓ All tests passed!
Passed: 10
Failed: 0
```

## Troubleshooting Setup

### Python Version Issues

```bash
# Check Python version
python3 --version  # Should be 3.10+

# If too old, install newer Python
# Ubuntu/Debian:
sudo apt update
sudo apt install python3.10 python3.10-venv

# macOS:
brew install python@3.10
```

### Node.js Version Issues

```bash
# Check Node version
node --version  # Should be 18+

# If using nvm:
nvm install 18
nvm use 18

# Otherwise, download from nodejs.org
```

### Node.js with nvm

If Node.js is installed via nvm, the setup script will automatically detect and use it. If you see "Node.js not found" but have nvm installed:

```bash
# Load nvm manually
source ~/.nvm/nvm.sh

# Then run setup
./setup.sh
```

### Virtual Environment Issues

```bash
# If venv creation fails
sudo apt install python3-venv  # Ubuntu/Debian

# If activation fails
# Make sure you're in the backend directory
cd backend
source venv/bin/activate
```

### Dependency Installation Issues

```bash
# Backend: If pip install fails
cd backend
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

# Frontend: If npm install fails
cd frontend
rm -rf node_modules package-lock.json
npm install
```

### Playwright Installation Issues

```bash
# If playwright install fails
cd backend
source venv/bin/activate
playwright install-deps  # Install system dependencies
playwright install chromium
```

### Port Already in Use

```bash
# Backend (port 8000)
lsof -ti:8000 | xargs kill -9

# Frontend (port 5173)
lsof -ti:5173 | xargs kill -9
```

## Next Steps

After successful setup:

1. Configure `.env` with your API keys
2. Start both servers (backend and frontend)
3. Access the application at http://localhost:5173
4. Upload a profile and try generating a CV

See `README.md` for usage instructions.
