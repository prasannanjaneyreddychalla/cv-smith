# Implementation Plan: AI CV Builder

## Overview

This implementation plan breaks down the AI CV Builder into discrete, testable tasks following the LangChain-first architecture. The system consists of a Python FastAPI backend with LangChain orchestration and a React TypeScript frontend. Each task builds incrementally toward a complete workflow: job scraping → profile parsing → CV generation → GitHub push → chat refinement.

## Tasks

- [x] 1. Set up project structure and core configuration
  - Create backend directory structure with FastAPI application skeleton
  - Create frontend directory structure with React TypeScript setup
  - Set up `.env.example` with all configuration keys documented
  - Create `.gitignore` to exclude `.env`, `runtime/`, and `node_modules/`
  - Initialize `runtime/` and `output/cvs/` directories
  - Set up Python virtual environment and install core dependencies (FastAPI, LangChain, python-dotenv)
  - Set up frontend with Vite, React, TypeScript, and Tailwind CSS
  - _Requirements: 11.1, 11.2, 11.3, 9.1, 9.2, 9.3_

- [x] 2. Implement configuration management and LangSmith tracing
  - [x] 2.1 Create configuration loader in `backend/app/config.py`
    - Implement `AppConfiguration` Pydantic model with all settings from design
    - Load configuration from `.env` file and environment variables
    - Implement precedence: shell environment > `.env` file
    - _Requirements: 11.1, 11.2, 11.5_
  
  - [x] 2.2 Implement LangSmith tracing configuration
    - Create `configure_tracing()` function to enable LangSmith based on environment variables
    - Implement custom `RedactingTracer` to redact user profile content and API keys
    - Add tracing initialization to FastAPI startup
    - _Requirements: 13.1, 13.2, 13.4, 13.6_

- [x] 3. Implement data models and session state management
  - [x] 3.1 Create Pydantic models in `backend/app/models.py`
    - Implement `JobDescription`, `UserProfile`, `LaTeXCV`, `ActiveSession` models
    - Implement `PipelineState` TypedDict for LangChain pipeline state
    - _Requirements: 10.1_
  
  - [x] 3.2 Implement active session manager
    - Create singleton session manager to maintain single `ActiveSession` instance
    - Implement session reset with confirmation prompt logic
    - Implement runtime file persistence (`current_job.json`, `current_cv.tex`)
    - _Requirements: 10.1, 10.2, 10.3, 10.5, 10.6, 9.1, 9.2_

- [x] 4. Implement AI provider abstraction
  - [x] 4.1 Create AI provider factory in `backend/app/ai_provider.py`
    - Implement `AIProviderFactory.create_model()` supporting OpenAI, Anthropic, Ollama, and custom endpoints
    - Configure 60-second timeout for all providers
    - _Requirements: 7.1, 3.6_
  
  - [x] 4.2 Implement model discovery utilities
    - Create `discover_models()` function for Ollama (query `/api/tags`)
    - Create `discover_models()` function for custom endpoints (query `/v1/models` with fallback)
    - _Requirements: 7.3, 7.4_

- [x] 5. Implement job scraper component
  - [x] 5.1 Create Playwright scraping utility in `backend/app/utils/scraping.py`
    - Implement Chrome profile path detection for Linux, macOS, Windows
    - Implement page loading with 30-second timeout
    - Implement text extraction with CSS selectors and full-page fallback
    - Handle HTTP errors, timeouts, and authentication-required states
    - _Requirements: 1.1, 1.2, 1.4, 1.5, 1.7_
  
  - [x] 5.2 Create `JobScraperChain` in `backend/app/chains/scraper.py`
    - Implement as LangChain `RunnableSerializable`
    - Parse extracted text into `JobDescription` schema
    - Return pipeline state with job description, title, and company
    - _Requirements: 1.2, 1.3, 12.1, 12.2_

- [x] 6. Implement profile parser component
  - [x] 6.1 Create file parsing utilities in `backend/app/utils/file_parser.py`
    - Implement PDF parsing using PyPDF2 or pdfplumber
    - Implement Markdown parsing preserving structure
    - Implement plain text loading
    - Enforce 10 MB file size limit with descriptive error
    - Detect file format and reject unsupported formats before size check
    - _Requirements: 2.1, 2.2, 2.3, 2.4_
  
  - [x] 6.2 Create `ProfileParserChain` in `backend/app/chains/parser.py`
    - Implement as LangChain `RunnableSerializable`
    - Aggregate multiple files into unified profile context
    - Detect and return profile sections (work experience, education, skills)
    - _Requirements: 2.5, 2.6, 12.1, 12.2_

- [x] 7. Implement CV generator component
  - [x] 7.1 Create LaTeX template in `backend/templates/cv_template.tex`
    - Design single-column ATS-friendly template
    - Include sections: Contact, Summary, Experience, Education, Skills, Certifications, Projects
    - Use only standard LaTeX packages
    - _Requirements: 4.1, 4.2, 4.3_
  
  - [x] 7.2 Create CV generation system prompt
    - Write system prompt emphasizing natural tone, ATS compatibility, single-column layout
    - Include instructions for tailoring content and omitting empty sections
    - Enforce 2-page maximum and quantified achievements
    - _Requirements: 3.2, 4.4, 4.5, 4.6_
  
  - [x] 7.3 Create `CVGeneratorChain` in `backend/app/chains/generator.py`
    - Implement as LangChain `RunnableSerializable` using `ChatPromptTemplate`
    - Integrate with AI provider via LangChain model abstraction
    - Generate filename from job title and company name
    - Handle 60-second timeout with retry capability
    - _Requirements: 3.1, 3.3, 3.4, 3.5, 3.6, 12.1, 12.2, 12.3_

- [x] 8. Implement GitHub integrator component
  - [x] 8.1 Create Git operations utility in `backend/app/utils/git_operations.py`
    - Implement repository clone/pull using GitPython
    - Implement file write, commit, and push operations
    - Verify remote ref update before reporting success
    - Handle authentication errors, network failures, and conflicts
    - _Requirements: 5.4, 5.6, 5.7_
  
  - [x] 8.2 Create `GitHubPushChain` in `backend/app/chains/github.py`
    - Implement as LangChain `RunnableSerializable`
    - Generate commit message: `cv: update for {job-title} at {company}`
    - Return push success status and remote SHA
    - _Requirements: 5.1, 5.2, 5.4, 5.7, 12.1, 12.2_

- [x] 9. Implement chat refinement component
  - [x] 9.1 Create chat system prompt
    - Write prompt for CV refinement assistant
    - Include instructions for explaining changes and warning about 2-page limit
    - Maintain ATS-friendly formatting in revisions
    - _Requirements: 6.6_
  
  - [x] 9.2 Create `ChatRefinementChain` in `backend/app/chains/chat.py`
    - Implement as LangChain `RunnableSerializable` with `ConversationBufferMemory`
    - Include current LaTeX CV as context in each message
    - Extract proposed changes from AI response
    - Maintain conversation history for session duration
    - _Requirements: 6.1, 6.2, 6.3, 6.5, 6.7, 12.1, 12.2, 12.4_

- [x] 10. Implement main LangChain pipeline
  - [x] 10.1 Create pipeline orchestrator in `backend/app/pipeline.py`
    - Chain together: Scraper → Parser → Generator → GitHub Push
    - Implement state passing using `RunnablePassthrough`
    - Implement review-edit-push loop with auto-push after chat refinements
    - Handle step failures with descriptive errors and retry capability
    - _Requirements: 12.1, 12.2, 12.5, 12.6, 5.8, 5.9, 5.10_
  
  - [x] 10.2 Implement output file management
    - Save generated CV to `./runtime/current_cv.tex`
    - Save permanent copy to `./output/cvs/{company}_{job-title}_{date}.tex`
    - Handle filename collisions with numeric suffix
    - _Requirements: 9.2, 9.3, 9.4_

- [x] 11. Checkpoint - Ensure backend pipeline is functional
  - Ensure all tests pass, ask the user if questions arise.

- [x] 12. Implement FastAPI REST endpoints
  - [x] 12.1 Create main FastAPI application in `backend/app/main.py`
    - Set up FastAPI app with CORS middleware for frontend
    - Initialize configuration and tracing on startup
    - _Requirements: 11.1, 13.1_
  
  - [x] 12.2 Implement job scraping endpoint
    - POST `/api/scrape` accepting job URL
    - Trigger `JobScraperChain` and return job description with preview
    - Handle session reset confirmation when active session exists
    - _Requirements: 1.3, 1.6, 10.2, 10.3, 10.4_
  
  - [x] 12.3 Implement profile upload endpoint
    - POST `/api/profile/upload` accepting multipart file upload
    - Trigger `ProfileParserChain` and return detected sections
    - _Requirements: 2.1, 2.2, 2.6_
  
  - [x] 12.4 Implement CV generation endpoint
    - POST `/api/generate` triggering `CVGeneratorChain`
    - Return LaTeX CV with preview structure
    - _Requirements: 3.3, 3.7_
  
  - [x] 12.5 Implement GitHub push endpoint
    - POST `/api/push` triggering `GitHubPushChain`
    - Return success status, commit SHA, and Overleaf link
    - _Requirements: 5.5, 5.7_
  
  - [x] 12.6 Implement chat refinement endpoint
    - POST `/api/chat` accepting user message
    - Trigger `ChatRefinementChain` and return AI response with diff
    - Auto-trigger GitHub push after change acceptance
    - _Requirements: 6.2, 6.3, 6.4, 5.9_
  
  - [x] 12.7 Implement model discovery endpoint
    - GET `/api/models/{provider}` returning available models
    - Support Ollama auto-detection and custom endpoint discovery
    - _Requirements: 7.3, 7.4, 7.5_
  
  - [x] 12.8 Implement configuration management endpoints
    - GET `/api/config` returning non-sensitive configuration
    - POST `/api/config` accepting configuration updates with .env persistence option
    - _Requirements: 11.4, 11.6_

- [x] 13. Implement frontend UI components
  - [x] 13.1 Create session context in `frontend/src/contexts/SessionContext.tsx`
    - Manage active session state (job description, profile, CV, chat history)
    - Implement session reset logic
    - _Requirements: 10.1, 10.2_
  
  - [x] 13.2 Create workflow stepper in `frontend/src/components/WorkflowStepper.tsx`
    - Display 6-step workflow with active/completed/pending states
    - Implement Google Slides-inspired styling with Tailwind CSS
    - _Requirements: 8.2, 8.3_
  
  - [x] 13.3 Create job URL input component in `frontend/src/components/JobUrlInput.tsx`
    - Input field for job URL with validation
    - Scrape button triggering `/api/scrape` endpoint
    - Display scraping status and job description preview
    - Show session reset confirmation when active session exists
    - _Requirements: 1.1, 1.6, 10.2, 10.3_
  
  - [x] 13.4 Create profile upload component in `frontend/src/components/ProfileUpload.tsx`
    - Drag-and-drop file upload with click-to-browse fallback
    - Display uploaded files with size information
    - Show detected sections after parsing
    - Display format and size errors inline
    - _Requirements: 2.1, 2.3, 2.4, 2.6, 8.7_
  
  - [x] 13.5 Create model selector component in `frontend/src/components/ModelSelector.tsx`
    - Provider dropdown (OpenAI, Anthropic, Ollama, Custom)
    - Dynamic model dropdown populated via `/api/models/{provider}`
    - API key input with session-only storage and .env save option
    - Custom endpoint configuration with base URL input
    - Connection test button
    - _Requirements: 7.1, 7.2, 7.3, 7.4, 7.5, 7.6_
  
  - [x] 13.6 Create CV preview component in `frontend/src/components/CVPreview.tsx`
    - Display CV structure outline (section headings and content preview)
    - Show generation progress indicator
    - Display timeout errors with retry button
    - _Requirements: 3.7, 6.7_
  
  - [x] 13.7 Create chat interface component in `frontend/src/components/ChatInterface.tsx`
    - Chat message display with user/AI distinction
    - Message input field with send button
    - Diff view for proposed changes with accept/reject buttons
    - Display 2-page warning when applicable
    - Show auto-push status message
    - _Requirements: 6.1, 6.2, 6.3, 6.4, 6.6, 6.7, 5.8, 5.9_
  
  - [x] 13.8 Create main app layout in `frontend/src/App.tsx`
    - Integrate all components with workflow stepper
    - Implement responsive layout (1024px minimum)
    - Apply Google Slides color palette and typography
    - Display inline errors near relevant steps
    - _Requirements: 8.1, 8.2, 8.4, 8.5, 8.6, 8.7_

- [x] 14. Implement API client in `frontend/src/api/client.ts`
  - Create typed API client functions for all backend endpoints
  - Handle HTTP errors and network failures
  - Implement request/response type definitions
  - _Requirements: 12.1, 12.2, 12.3, 12.4, 12.5, 12.6, 12.7, 12.8_

- [x] 15. Implement security and credential handling
  - [x] 15.1 Ensure API keys never exposed to frontend
    - Verify all AI provider calls proxied through backend
    - Verify API keys never included in frontend responses
    - _Requirements: 11.7_
  
  - [x] 15.2 Implement input validation on backend
    - Validate job URL format (HTTP/HTTPS only)
    - Validate file sizes and formats before processing
    - Sanitize all user inputs to prevent injection attacks
    - _Requirements: 1.4, 2.3, 2.4_

- [x] 16. Implement end-to-end workflow integration
  - [x] 16.1 Wire frontend components to backend API
    - Connect job URL input to scraping endpoint
    - Connect profile upload to parsing endpoint
    - Connect model selector to discovery and generation endpoints
    - Connect chat interface to refinement and auto-push endpoints
    - _Requirements: 12.1, 12.2, 12.3, 12.4, 12.5, 12.6_
  
  - [x] 16.2 Implement complete pipeline flow
    - Test full workflow: URL → scrape → profile → generate → push → chat → auto-push
    - Verify session reset clears all state correctly
    - Verify LangSmith traces capture all pipeline steps
    - _Requirements: 10.1, 10.2, 10.3, 10.5, 13.2, 13.3_

- [x] 17. Create documentation and deployment artifacts
  - [x] 17.1 Create comprehensive README.md
    - Document installation steps for backend and frontend
    - Document all `.env` configuration keys with examples
    - Document workflow usage and troubleshooting
    - _Requirements: 11.3_
  
  - [x] 17.2 Enhance .env.example with detailed documentation
    - Include all AI provider keys with placeholder values
    - Include GitHub configuration keys
    - Include LangSmith tracing keys
    - Add inline comments describing each key with examples
    - Add troubleshooting tips for common configuration issues
    - _Requirements: 11.3, 11.5, 13.5_
  
  - [x] 17.3 Create backend requirements.txt
    - Pin all Python dependencies with versions
    - Include: fastapi, uvicorn, langchain, langchain-openai, langchain-anthropic, langchain-ollama, playwright, gitpython, pypdf2, python-dotenv, pydantic
    - _Requirements: Technology Stack_
  
  - [x] 17.4 Create frontend package.json
    - Include: react, typescript, vite, tailwindcss, axios
    - Configure build and dev scripts
    - _Requirements: Technology Stack_
  
  - [x] 17.5 Create setup script for automated installation
    - Write `setup.sh` script for Linux/macOS that automates:
      - Python virtual environment creation
      - Backend dependency installation
      - Playwright browser installation
      - Frontend dependency installation
      - Directory structure creation
      - .env file initialization from .env.example
    - Include error handling and progress indicators
    - Add Windows equivalent `setup.ps1` PowerShell script
    - _Requirements: 11.1, 11.2, 11.3_
  
  - [x] 17.6 Create deployment guide
    - Document production deployment considerations
    - Include Docker containerization instructions (optional)
    - Document environment-specific configuration
    - Include security best practices for production
    - Document backup and recovery procedures
    - _Requirements: 11.1, 11.7_

- [x] 18. Final checkpoint - End-to-end testing and validation
  - [x] 18.1 Test complete workflow with all AI providers
    - Test with OpenAI (GPT-4o and GPT-4o-mini)
    - Test with Anthropic (Claude 3.5 Sonnet and Claude 3 Haiku)
    - Test with Ollama (local models)
    - Test with custom OpenAI-compatible endpoint
    - Verify CV quality and ATS compatibility for each provider
    - _Requirements: 7.1, 3.1, 3.2, 3.3_
  
  - [x] 18.2 Test error handling and edge cases
    - Test invalid job URLs (404, timeout, authentication required)
    - Test unsupported file formats and oversized files
    - Test API key validation and error messages
    - Test GitHub push failures (invalid token, network errors)
    - Test session reset confirmation and state clearing
    - _Requirements: 1.4, 1.5, 1.7, 2.3, 2.4, 5.6, 10.2, 10.3_
  
  - [x] 18.3 Test chat refinement and auto-push
    - Test multiple refinement iterations
    - Test accepting and rejecting changes
    - Test 2-page warning display
    - Test automatic GitHub push after accepting changes
    - Verify conversation history maintenance
    - _Requirements: 6.1, 6.2, 6.3, 6.4, 6.6, 5.9_
  
  - [x] 18.4 Verify LangSmith tracing (if enabled)
    - Verify all pipeline steps appear in traces
    - Verify sensitive data redaction (user profile, API keys)
    - Verify trace metadata (model name, token usage, timing)
    - Test trace viewing and debugging in LangSmith UI
    - _Requirements: 13.1, 13.2, 13.3, 13.4, 13.6_
  
  - [x] 18.5 Test session isolation and file management
    - Test starting new job with active session
    - Verify runtime files are overwritten correctly
    - Verify permanent CV archive in output/cvs/
    - Test filename collision handling
    - Verify no data carryover between sessions
    - _Requirements: 10.1, 10.2, 10.3, 10.5, 10.6, 9.1, 9.2, 9.3, 9.4_
  
  - [x] 18.6 Performance and usability testing
    - Test with large profile files (near 10 MB limit)
    - Test with complex job descriptions
    - Measure end-to-end workflow timing
    - Test UI responsiveness at different screen sizes (1024px-2560px)
    - Verify loading indicators and progress feedback
    - _Requirements: 2.3, 8.4, 8.5_

## Notes

- The design document specifies Python (FastAPI, LangChain) for backend and TypeScript (React) for frontend, so no language selection is needed
- This is a full-stack application with clear separation between backend (Python) and frontend (TypeScript)
- LangChain orchestration is central to the architecture - all workflow logic is implemented as chains
- LangSmith tracing is optional but recommended for debugging and observability
- The single-session model means all state is ephemeral except for archived CVs in `./output/cvs/`
- GitHub integration is the only path to Overleaf (no browser automation)
- Security is critical: API keys must never reach the frontend, and all sensitive data must be redacted from traces
- The UI follows Google Slides aesthetics with minimal, clean design
- Each task references specific requirements for traceability
- Checkpoints ensure incremental validation at major milestones
- Most implementation is complete; remaining tasks focus on documentation enhancement and comprehensive testing

## Task Dependency Graph

```json
{
  "waves": [
    { "id": 0, "tasks": ["17.2", "17.5", "17.6"] },
    { "id": 1, "tasks": ["18.1", "18.2"] },
    { "id": 2, "tasks": ["18.3", "18.4", "18.5"] },
    { "id": 3, "tasks": ["18.6"] }
  ]
}
```
