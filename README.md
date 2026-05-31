# AI CV Builder

An AI-powered CV generation tool that creates tailored LaTeX CVs from job postings and your profile.

## Features

- **Job Scraping**: Automatically extract job requirements from URLs
- **Profile Parsing**: Upload your resume/CV in multiple formats (PDF, DOCX, TXT, MD)
- **AI Generation**: Generate tailored LaTeX CVs using OpenAI, Ollama, or custom endpoints
- **Chat Refinement**: Iteratively improve your CV through conversational AI
- **GitHub Integration**: Auto-sync to Overleaf via GitHub
- **LangChain Orchestration**: Full workflow powered by LangChain 0.3.x
- **LangSmith Tracing**: Optional observability for debugging

## Quick Start

### 1. Setup

Run the automated setup script:

```bash
./setup.sh
```

Or manually:

```bash
# Backend
cd backend
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Frontend
cd frontend
npm install
```

### 2. Configure

Create `.env` in project root:

```bash
# Required: Choose one AI provider
OPENAI_API_KEY=sk-...
# OR
CUSTOM_ENDPOINT_URL=https://your-endpoint/v1
CUSTOM_ENDPOINT_API_KEY=your_key

# Optional: GitHub integration
GITHUB_TOKEN=ghp_...
GITHUB_REPO_URL=https://github.com/username/cv-repo
GITHUB_BRANCH=main

# Optional: LangSmith tracing
LANGCHAIN_TRACING_V2=true
LANGCHAIN_API_KEY=ls_...
LANGCHAIN_PROJECT=ai-cv-builder
```

See `.env.example` for all options.

### 3. Run

```bash
# Terminal 1 - Backend
cd backend
source venv/bin/activate
uvicorn app.main:app --reload

# Terminal 2 - Frontend
cd frontend
npm run dev
```

Access at: http://localhost:5173 (or 5174 if 5173 is in use)

## Usage

1. **Upload Profile**: Upload your resume/CV files
2. **Enter Job URL**: Paste the job posting URL
3. **Select Model**: Choose your AI model
4. **Generate CV**: Click generate and wait
5. **Refine**: Use chat to improve the CV
6. **Download**: Get the LaTeX file
7. **Push to GitHub** (optional): Sync to Overleaf

## Architecture

- **Frontend**: React + TypeScript + Vite + Tailwind CSS
- **Backend**: FastAPI + Python 3.10+
- **AI Orchestration**: LangChain 0.3.x
- **Scraping**: Playwright (uses your Chrome profile)
- **CV Format**: LaTeX (ATS-friendly, single-column)

## API Endpoints

- `GET /health` - Health check
- `POST /api/scrape` - Scrape job listing
- `POST /api/profile/upload` - Upload profile files
- `POST /api/generate` - Generate CV
- `POST /api/chat` - Refine CV via chat
- `POST /api/accept-changes` - Accept chat changes
- `POST /api/push` - Push to GitHub
- `POST /api/reset` - Reset session
- `GET /api/models/{provider}` - Discover models

Full API docs: http://127.0.0.1:8000/docs

## Testing

```bash
# Test API endpoints
./test_api.sh

# Manual testing
# See TROUBLESHOOTING.md for test procedures
```

## Troubleshooting

See `TROUBLESHOOTING.md` for common issues and solutions.

Quick fixes:

```bash
# Backend won't start (port in use)
lsof -ti:8000 | xargs kill -9

# Frontend won't start (port in use)
lsof -ti:5173 | xargs kill -9

# Dependencies issues
./setup.sh  # Re-run setup
```

## Project Structure

```
cv_builder/
├── backend/
│   ├── app/
│   │   ├── chains/          # LangChain components
│   │   ├── utils/           # Utilities (scraping, parsing, etc.)
│   │   ├── main.py          # FastAPI app
│   │   ├── pipeline.py      # Workflow orchestration
│   │   └── ...
│   ├── templates/           # LaTeX template
│   ├── requirements.txt
│   └── venv/
├── frontend/
│   ├── src/
│   │   ├── components/      # React components
│   │   ├── api/             # API client
│   │   └── ...
│   ├── package.json
│   └── node_modules/
├── .env                     # Configuration (create from .env.example)
├── .env.example
├── setup.sh                 # Automated setup
├── test_api.sh              # API testing
└── README.md                # This file
```

## Requirements

- Python 3.10+
- Node.js 18+
- Chrome/Chromium browser
- Git

## Development

### Backend

```bash
cd backend
source venv/bin/activate
uvicorn app.main:app --reload  # Auto-reload on changes
```

### Frontend

```bash
cd frontend
npm run dev  # Development server
npm run build  # Production build
npm run lint  # Lint code
```

## Deployment

For production deployment, see `DEPLOYMENT.md`.

## License

[Your License Here]

## Support

- Check `TROUBLESHOOTING.md` for common issues
- Review `.env.example` for configuration options
- Run `./test_api.sh` to verify API health
- Check server logs for errors

## Technical Notes

- Uses LangChain 0.3.x (migrated from 0.1.x)
- Lazy initialization for LLM-dependent chains
- Chrome profile reuse for authenticated scraping
- Single-job session model (starting new job wipes state)
- Auto-push to GitHub after chat refinement
