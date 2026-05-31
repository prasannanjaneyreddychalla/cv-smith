# Troubleshooting Guide

## Quick Diagnostics

```bash
# Check if servers are running
curl http://127.0.0.1:8000/health  # Backend
curl http://localhost:5173/        # Frontend

# Run API test suite
./test_api.sh
```

## Common Issues

### Backend Won't Start

#### "Address already in use"
```bash
lsof -ti:8000 | xargs kill -9
cd backend && source venv/bin/activate && uvicorn app.main:app --reload
```

#### "ModuleNotFoundError"
```bash
cd backend
source venv/bin/activate
pip install -r requirements.txt
```

#### "Expected a Runnable" Error
This should be fixed. If you see it:
```bash
# Restart backend
cd backend
source venv/bin/activate
uvicorn app.main:app --reload
```

### Frontend Won't Start

#### Port in use
```bash
lsof -ti:5173 | xargs kill -9  # or 5174
cd frontend && npm run dev
```

#### "Cannot find module"
```bash
cd frontend
npm install
```

### CORS Errors

Backend allows ports 5173, 5174, 3000. If using different port, edit `backend/app/main.py`:
```python
allow_origins=["http://localhost:YOUR_PORT"]
```

### API Errors

#### "Missing job description or user profile"
Follow workflow order:
1. Upload profile files
2. Scrape job URL
3. Generate CV

#### "No LaTeX CV available"
Generate CV before trying to refine or push.

#### "GitHub repository URL or token not configured"
Add to `.env`:
```bash
GITHUB_TOKEN=ghp_...
GITHUB_REPO_URL=https://github.com/username/repo
```

### Scraping Issues

#### "Page loaded but no meaningful content found"
- Page may be JavaScript-heavy (wait longer)
- Try the URL in your browser first
- Check if page requires login

#### "Cannot resolve domain name"
- Check internet connection
- Verify URL is correct

### Model/Provider Issues

#### "Failed to discover Ollama models"
```bash
# Start Ollama
ollama serve

# Or use OpenAI/custom endpoint instead
```

#### "Invalid API key"
Check `.env` has correct key:
```bash
OPENAI_API_KEY=sk-...
# OR
CUSTOM_ENDPOINT_API_KEY=your_key
```

## Reset Everything

If nothing works:

```bash
# Stop all servers
lsof -ti:8000 | xargs kill -9
lsof -ti:5173 | xargs kill -9

# Reinstall backend
cd backend
rm -rf venv
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Reinstall frontend
cd frontend
rm -rf node_modules package-lock.json
npm install

# Restart
cd backend && source venv/bin/activate && uvicorn app.main:app --reload &
cd frontend && npm run dev
```

## Getting Help

1. Check `README.md` for basic usage
2. Check `SETUP.md` for installation issues
3. Run `./test_api.sh` to verify API
4. Check backend logs for errors
5. Check browser console (F12) for frontend errors

When reporting issues, include:
- Error message (full text)
- Backend logs
- Output of `./test_api.sh`
- Python version: `python --version`
- Node version: `node --version`
