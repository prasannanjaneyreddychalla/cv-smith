# Design Document: AI CV Builder

## Overview

The AI CV Builder is a web application that orchestrates an end-to-end workflow for generating tailored, ATS-friendly CVs in LaTeX format. The system is built on LangChain as its orchestration backbone, with LangSmith providing comprehensive observability. The application follows a single-job-at-a-time model where each new job completely replaces the previous session state.

### Core Design Principles

1. **LangChain-First Architecture**: All workflow logic is implemented as LangChain pipelines, chains, and runnables
2. **Single Active Session**: Only one job context exists at any time; starting a new job clears all previous state
3. **GitHub-Only Overleaf Integration**: No browser automation; all Overleaf updates flow through GitHub Git sync
4. **Provider-Agnostic AI**: Support for OpenAI, Anthropic, Ollama, and custom OpenAI-compatible endpoints
5. **Full Observability**: Every pipeline run is traced in LangSmith with detailed span hierarchy
6. **Minimal UI**: Clean, Google Slides-inspired interface with step-by-step workflow

### Technology Stack

- **Backend Framework**: Python with FastAPI for REST API endpoints
- **Orchestration**: LangChain (langchain-core, langchain-community)
- **Observability**: LangSmith tracing
- **AI Providers**: langchain-openai, langchain-anthropic, langchain-ollama
- **Web Scraping**: Playwright (for Chrome automation with existing profile)
- **Git Operations**: GitPython
- **Frontend**: React with TypeScript
- **UI Framework**: Tailwind CSS (for Google Slides aesthetic)
- **State Management**: React Context API
- **Configuration**: python-dotenv for .env file management

---

## Architecture

### High-Level System Architecture


```mermaid
graph TB
    UI[React Frontend] --> API[FastAPI Backend]
    API --> Pipeline[LangChain Pipeline]
    
    Pipeline --> Scraper[Job Scraper]
    Pipeline --> Parser[Profile Parser]
    Pipeline --> Generator[CV Generator]
    Pipeline --> Chat[Chat Interface]
    Pipeline --> GitIntegrator[GitHub Integrator]
    
    Scraper --> Chrome[Playwright + Chrome Profile]
    Parser --> Files[Local File System]
    Generator --> AI[AI Provider Abstraction]
    Chat --> AI
    GitIntegrator --> GitHub[GitHub API]
    
    AI --> OpenAI[OpenAI]
    AI --> Anthropic[Anthropic]
    AI --> Ollama[Ollama Local]
    AI --> Custom[Custom OpenAI-Compatible]
    
    GitHub --> Overleaf[Overleaf Git Sync]
    
    Pipeline --> LangSmith[LangSmith Tracing]
    
    API --> RuntimeStore[Runtime Storage]
    API --> OutputStore[Output Storage]
    API --> ConfigStore[.env Configuration]
```

### LangChain Pipeline Architecture

The entire workflow is implemented as a LangChain pipeline with the following structure:


```mermaid
graph LR
    Start[Job URL Input] --> Scrape[Scrape Chain]
    Scrape --> Parse[Profile Parse Chain]
    Parse --> Generate[CV Generation Chain]
    Generate --> Push[GitHub Push Chain]
    Push --> Review{User Review}
    Review -->|Changes Needed| ChatLoop[Chat Refinement Chain]
    ChatLoop --> AutoPush[Auto GitHub Push]
    AutoPush --> Review
    Review -->|Final| End[Complete]
```

**Pipeline State Flow**:
- Each chain outputs a structured state object
- State is automatically passed to the next chain
- LangChain's `RunnablePassthrough` and `RunnableParallel` manage state threading
- Memory components maintain chat history within the active session

---

## Components and Interfaces

### 1. Job Scraper Component

**Purpose**: Extract job description content from a URL using the system's Chrome browser with existing login sessions.

**Implementation**:
- Uses Playwright in Python to launch Chrome with the user's default profile
- Profile path detection: `~/.config/google-chrome/Default` (Linux), `~/Library/Application Support/Google/Chrome/Default` (macOS), `%LOCALAPPDATA%\Google\Chrome\User Data\Default` (Windows)
- Waits for page load with 30-second timeout
- Extracts text content using CSS selectors and fallback to full page text


**LangChain Integration**:
```python
class JobScraperChain(RunnableSerializable):
    """LangChain runnable for job scraping"""
    
    def invoke(self, input: dict) -> dict:
        url = input["job_url"]
        job_description = self._scrape_with_playwright(url)
        return {
            **input,
            "job_description": job_description,
            "job_title": job_description.get("title"),
            "company": job_description.get("company")
        }
```

**Interface**:
- **Input**: `{"job_url": str}`
- **Output**: `{"job_url": str, "job_description": JobDescription, "job_title": str, "company": str}`
- **JobDescription Schema**:
  ```python
  {
      "title": str,
      "company": str,
      "responsibilities": List[str],
      "required_qualifications": List[str],
      "preferred_qualifications": List[str],
      "raw_text": str
  }
  ```

**Error Handling**:
- HTTP errors (non-200): Return error state with descriptive message
- Timeout (>30s): Return timeout error state
- Authentication required: Detect and return auth-required error state


### 2. Profile Parser Component

**Purpose**: Load and parse user profile files (plain text, Markdown, PDF) into a unified context.

**Implementation**:
- File type detection via MIME type and extension
- PDF parsing using PyPDF2 or pdfplumber
- Markdown parsing preserving structure
- Plain text direct loading
- 10 MB file size limit enforcement
- Multi-file aggregation into single profile context

**LangChain Integration**:
```python
class ProfileParserChain(RunnableSerializable):
    """LangChain runnable for profile parsing"""
    
    def invoke(self, input: dict) -> dict:
        profile_files = input["profile_files"]
        parsed_profiles = [self._parse_file(f) for f in profile_files]
        unified_profile = self._merge_profiles(parsed_profiles)
        return {
            **input,
            "user_profile": unified_profile,
            "profile_sections": self._detect_sections(unified_profile)
        }
```

**Interface**:
- **Input**: `{"profile_files": List[FileUpload]}`
- **Output**: `{"user_profile": str, "profile_sections": List[str]}`


### 3. CV Generator Component

**Purpose**: Generate tailored LaTeX CV using AI based on job description and user profile.

**Implementation**:
- Uses LangChain's model abstraction (`ChatOpenAI`, `ChatAnthropic`, `ChatOllama`)
- System prompt engineering for ATS-friendly, human-toned output
- Structured output parsing to ensure valid LaTeX
- 60-second timeout with retry capability
- Template-based LaTeX generation

**System Prompt Structure**:
```
You are an expert CV writer specializing in ATS-friendly LaTeX CVs.

REQUIREMENTS:
- Write in natural, human tone (not robotic or keyword-stuffed)
- Use single-column layout (no tables, graphics, or multi-column)
- Include only standard LaTeX packages
- Tailor content to the job description
- Emphasize relevant experience and skills
- Include quantified achievements where available
- Limit to 2 pages maximum
- Omit empty sections

OUTPUT FORMAT:
Complete, compilable LaTeX document using the provided template.

JOB DESCRIPTION:
{job_description}

USER PROFILE:
{user_profile}

LATEX TEMPLATE:
{latex_template}
```


**LangChain Integration**:
```python
class CVGeneratorChain(RunnableSerializable):
    """LangChain runnable for CV generation"""
    
    def __init__(self, llm: BaseChatModel):
        self.llm = llm
        self.prompt = ChatPromptTemplate.from_messages([
            ("system", SYSTEM_PROMPT),
            ("user", "Generate CV for:\nJob: {job_description}\nProfile: {user_profile}")
        ])
        self.chain = self.prompt | self.llm | StrOutputParser()
    
    def invoke(self, input: dict) -> dict:
        latex_cv = self.chain.invoke({
            "job_description": input["job_description"],
            "user_profile": input["user_profile"],
            "latex_template": LATEX_TEMPLATE
        })
        return {
            **input,
            "latex_cv": latex_cv,
            "cv_filename": self._generate_filename(input["job_title"], input["company"])
        }
```

**Interface**:
- **Input**: `{"job_description": JobDescription, "user_profile": str, "job_title": str, "company": str}`
- **Output**: `{"latex_cv": str, "cv_filename": str}`


### 4. Chat Interface Component

**Purpose**: Enable iterative CV refinement through conversational AI interaction.

**Implementation**:
- Uses LangChain's `ConversationBufferMemory` for chat history
- Includes current LaTeX CV as context in each message
- Generates diff view for proposed changes
- Maintains draft changes in memory until accepted

**LangChain Integration**:
```python
class ChatRefinementChain(RunnableSerializable):
    """LangChain runnable for chat-based CV refinement"""
    
    def __init__(self, llm: BaseChatModel):
        self.llm = llm
        self.memory = ConversationBufferMemory(return_messages=True)
        self.prompt = ChatPromptTemplate.from_messages([
            ("system", CHAT_SYSTEM_PROMPT),
            MessagesPlaceholder(variable_name="history"),
            ("user", "{user_message}")
        ])
        self.chain = self.prompt | self.llm | StrOutputParser()
    
    def invoke(self, input: dict) -> dict:
        response = self.chain.invoke({
            "user_message": input["message"],
            "current_cv": input["latex_cv"],
            "history": self.memory.load_memory_variables({})["history"]
        })
        self.memory.save_context(
            {"input": input["message"]},
            {"output": response}
        )
        return {
            **input,
            "chat_response": response,
            "proposed_changes": self._extract_changes(response)
        }
```


**Interface**:
- **Input**: `{"message": str, "latex_cv": str}`
- **Output**: `{"chat_response": str, "proposed_changes": dict}`

**Chat System Prompt**:
```
You are a CV refinement assistant. The user has a LaTeX CV and wants to make changes.

CURRENT CV:
{current_cv}

INSTRUCTIONS:
- Understand the user's requested change
- Provide the updated LaTeX code
- Explain what you changed and why
- Warn if changes would exceed 2 pages
- Maintain ATS-friendly formatting

Respond with the complete updated LaTeX document.
```

### 5. GitHub Integrator Component

**Purpose**: Commit and push LaTeX CV to GitHub repository linked to Overleaf.

**Implementation**:
- Uses GitPython for Git operations
- Stores repo URL, branch, and token in configuration
- Generates commit messages: `cv: update for {job-title} at {company}`
- Verifies remote ref update before reporting success
- Auto-push after chat refinements


**LangChain Integration**:
```python
class GitHubPushChain(RunnableSerializable):
    """LangChain runnable for GitHub push operations"""
    
    def __init__(self, repo_url: str, branch: str, token: str):
        self.repo_url = repo_url
        self.branch = branch
        self.token = token
    
    def invoke(self, input: dict) -> dict:
        latex_cv = input["latex_cv"]
        job_title = input["job_title"]
        company = input["company"]
        
        commit_message = f"cv: update for {job_title} at {company}"
        success, remote_sha = self._push_to_github(latex_cv, commit_message)
        
        return {
            **input,
            "push_success": success,
            "remote_sha": remote_sha,
            "commit_message": commit_message
        }
    
    def _push_to_github(self, content: str, message: str) -> Tuple[bool, str]:
        # Clone or pull repo, write file, commit, push, verify remote ref
        pass
```

**Interface**:
- **Input**: `{"latex_cv": str, "job_title": str, "company": str}`
- **Output**: `{"push_success": bool, "remote_sha": str, "commit_message": str}`


### 6. AI Provider Abstraction

**Purpose**: Unified interface for multiple AI providers with runtime switching.

**Implementation**:
```python
class AIProviderFactory:
    """Factory for creating LangChain chat models"""
    
    @staticmethod
    def create_model(provider: str, model_name: str, api_key: str = None, 
                     base_url: str = None) -> BaseChatModel:
        if provider == "openai":
            return ChatOpenAI(model=model_name, api_key=api_key, timeout=60)
        elif provider == "anthropic":
            return ChatAnthropic(model=model_name, api_key=api_key, timeout=60)
        elif provider == "ollama":
            return ChatOllama(model=model_name, base_url="http://localhost:11434")
        elif provider == "custom":
            return ChatOpenAI(model=model_name, api_key=api_key, 
                            base_url=base_url, timeout=60)
        else:
            raise ValueError(f"Unsupported provider: {provider}")
```

**Supported Providers**:
- **OpenAI**: GPT-4o, GPT-4o-mini
- **Anthropic**: Claude 3.5 Sonnet, Claude 3 Haiku
- **Ollama**: Auto-detected local models via `/api/tags` endpoint
- **Custom**: Any OpenAI-compatible endpoint with model discovery via `/v1/models`


### 7. Model Selector Component

**Purpose**: UI component for AI provider and model selection with auto-discovery.

**Implementation**:
- Dropdown for provider selection (OpenAI, Anthropic, Ollama, Custom)
- Dynamic model list population based on provider
- API key input (session-only storage)
- Custom endpoint configuration with model discovery fallback

**Model Discovery**:
```python
async def discover_models(provider: str, base_url: str = None, 
                         api_key: str = None) -> List[str]:
    if provider == "ollama":
        response = await httpx.get("http://localhost:11434/api/tags")
        return [model["name"] for model in response.json()["models"]]
    elif provider == "custom":
        try:
            response = await httpx.get(f"{base_url}/v1/models", 
                                      headers={"Authorization": f"Bearer {api_key}"})
            return [model["id"] for model in response.json()["data"]]
        except:
            return []  # Fallback to manual input
    else:
        return PREDEFINED_MODELS[provider]
```

---

## Data Models

### Active Session State


```python
from pydantic import BaseModel
from typing import List, Optional
from datetime import datetime

class JobDescription(BaseModel):
    """Structured job description data"""
    title: str
    company: str
    responsibilities: List[str]
    required_qualifications: List[str]
    preferred_qualifications: List[str]
    raw_text: str
    scraped_at: datetime

class UserProfile(BaseModel):
    """Parsed user profile data"""
    raw_content: str
    sections: List[str]
    file_names: List[str]
    parsed_at: datetime

class LaTeXCV(BaseModel):
    """Generated LaTeX CV"""
    content: str
    filename: str
    job_title: str
    company: str
    generated_at: datetime
    version: int  # Increments with each chat refinement

class ActiveSession(BaseModel):
    """Single active job session state"""
    session_id: str
    job_description: Optional[JobDescription] = None
    user_profile: Optional[UserProfile] = None
    latex_cv: Optional[LaTeXCV] = None
    chat_history: List[dict] = []
    created_at: datetime
    updated_at: datetime
```


### Configuration Model

```python
class AppConfiguration(BaseModel):
    """Application configuration from .env"""
    # AI Provider Settings
    openai_api_key: Optional[str] = None
    anthropic_api_key: Optional[str] = None
    custom_endpoint_url: Optional[str] = None
    custom_endpoint_api_key: Optional[str] = None
    custom_model_name: Optional[str] = None
    
    # GitHub Settings
    github_token: Optional[str] = None
    github_repo_url: Optional[str] = None
    github_branch: str = "main"
    
    # Overleaf Settings
    overleaf_project_url: Optional[str] = None
    
    # LangSmith Settings
    langchain_tracing_v2: bool = False
    langchain_api_key: Optional[str] = None
    langchain_project: Optional[str] = None
    langchain_endpoint: Optional[str] = None
    
    # File Paths
    runtime_dir: str = "./runtime"
    output_dir: str = "./output/cvs"
```

### LangChain Pipeline State

```python
class PipelineState(TypedDict):
    """State passed through LangChain pipeline"""
    job_url: str
    job_description: JobDescription
    user_profile: str
    job_title: str
    company: str
    latex_cv: str
    cv_filename: str
    push_success: bool
    remote_sha: str
    error: Optional[str]
```


---

## File Structure and Storage Strategy

### Directory Layout

```
cv_builder/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py                 # FastAPI application
│   │   ├── config.py               # Configuration management
│   │   ├── models.py               # Pydantic models
│   │   ├── chains/
│   │   │   ├── __init__.py
│   │   │   ├── scraper.py          # JobScraperChain
│   │   │   ├── parser.py           # ProfileParserChain
│   │   │   ├── generator.py        # CVGeneratorChain
│   │   │   ├── chat.py             # ChatRefinementChain
│   │   │   └── github.py           # GitHubPushChain
│   │   ├── pipeline.py             # Main LangChain pipeline
│   │   ├── ai_provider.py          # AIProviderFactory
│   │   └── utils/
│   │       ├── scraping.py
│   │       ├── file_parser.py
│   │       └── git_operations.py
│   ├── templates/
│   │   └── cv_template.tex         # LaTeX template
│   └── requirements.txt
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── JobUrlInput.tsx
│   │   │   ├── ProfileUpload.tsx
│   │   │   ├── ModelSelector.tsx
│   │   │   ├── CVPreview.tsx
│   │   │   ├── ChatInterface.tsx
│   │   │   └── WorkflowStepper.tsx
│   │   ├── contexts/
│   │   │   └── SessionContext.tsx
│   │   ├── api/
│   │   │   └── client.ts
│   │   └── App.tsx
│   ├── package.json
│   └── tailwind.config.js
├── runtime/
│   ├── current_job.json            # Active session job description
│   └── current_cv.tex              # Active session LaTeX CV
├── output/
│   └── cvs/                        # Permanent CV storage
├── .env                            # Configuration (gitignored)
├── .env.example                    # Configuration template
└── README.md
```


### Storage Strategy

**Runtime Storage** (`./runtime/`):
- **Purpose**: Hold current active session state
- **Files**:
  - `current_job.json`: Job description for active session
  - `current_cv.tex`: Latest LaTeX CV for active session
- **Lifecycle**: Overwritten on each new job; cleared on session reset
- **Persistence**: Local filesystem only

**Output Storage** (`./output/cvs/`):
- **Purpose**: Permanent archive of all generated CVs
- **Naming**: `{company}_{job-title}_{YYYY-MM-DD}.tex`
- **Collision Handling**: Append numeric suffix (`_2`, `_3`, etc.)
- **Lifecycle**: Never deleted; grows indefinitely

**Configuration Storage** (`.env`):
- **Purpose**: Persist credentials and settings across sessions
- **Security**: Gitignored; never committed
- **Keys**: API keys, GitHub token, repo URL, branch, Overleaf URL, LangSmith settings
- **Access**: Read at startup; updated via settings UI with user confirmation

**Session Storage** (In-memory):
- **Purpose**: Hold sensitive data during runtime
- **Data**: API keys (if not in .env), chat history, draft changes
- **Lifecycle**: Cleared on page reload or session reset

---

## LangSmith Tracing Integration

### Trace Hierarchy


```
Top-Level Trace: CV Generation Run
├── Span: Job Scraping
│   ├── Input: job_url
│   ├── Output: job_description
│   └── Metadata: scrape_duration, page_load_time
├── Span: Profile Parsing
│   ├── Input: profile_files
│   ├── Output: user_profile
│   └── Metadata: file_count, total_size
├── Span: CV Generation
│   ├── Input: job_description, user_profile
│   ├── Output: latex_cv
│   ├── Metadata: model_name, provider, token_count
│   └── Child Span: LLM Call
│       ├── Input: prompt
│       ├── Output: completion
│       └── Metadata: latency, tokens_used
├── Span: GitHub Push
│   ├── Input: latex_cv, commit_message
│   ├── Output: remote_sha
│   └── Metadata: push_duration, branch
└── Span: Chat Refinement Loop
    ├── Span: Chat Turn 1
    │   ├── Input: user_message, current_cv
    │   ├── Output: revised_cv
    │   └── Child Span: LLM Call
    ├── Span: Auto Push 1
    └── Span: Chat Turn 2
        └── ...
```

### Tracing Configuration

```python
import os
from langsmith import Client

def configure_tracing():
    """Configure LangSmith tracing from environment"""
    if os.getenv("LANGCHAIN_TRACING_V2", "false").lower() == "true":
        os.environ["LANGCHAIN_TRACING_V2"] = "true"
        os.environ["LANGCHAIN_API_KEY"] = os.getenv("LANGCHAIN_API_KEY")
        os.environ["LANGCHAIN_PROJECT"] = os.getenv("LANGCHAIN_PROJECT", "ai-cv-builder")
        if endpoint := os.getenv("LANGCHAIN_ENDPOINT"):
            os.environ["LANGCHAIN_ENDPOINT"] = endpoint
```


### Data Redaction

**Sensitive Data Handling**:
- User profile content: Redacted in traces (replaced with `<REDACTED: {length} chars>`)
- API keys: Never included in traces
- GitHub token: Never included in traces
- Job description: Included (not sensitive)
- LaTeX CV: Included (output artifact)

```python
from langchain.callbacks import LangChainTracer

class RedactingTracer(LangChainTracer):
    """Custom tracer with sensitive data redaction"""
    
    def _redact_sensitive_data(self, data: dict) -> dict:
        if "user_profile" in data:
            length = len(data["user_profile"])
            data["user_profile"] = f"<REDACTED: {length} chars>"
        if "api_key" in data:
            data["api_key"] = "<REDACTED>"
        if "github_token" in data:
            data["github_token"] = "<REDACTED>"
        return data
```

---

## UI/UX Design

### Design System

**Color Palette** (Google Slides-inspired):
- **Background**: `#FFFFFF` (white)
- **Surface**: `#F8F9FA` (light gray)
- **Border**: `#DADCE0` (subtle gray)
- **Text Primary**: `#202124` (near black)
- **Text Secondary**: `#5F6368` (medium gray)
- **Accent**: `#1A73E8` (Google blue)
- **Accent Hover**: `#1765CC`
- **Success**: `#1E8E3E` (green)
- **Error**: `#D93025` (red)


**Typography**:
- **Font Family**: `'Google Sans', 'Roboto', sans-serif`
- **Heading**: 24px, 600 weight
- **Subheading**: 18px, 500 weight
- **Body**: 14px, 400 weight
- **Caption**: 12px, 400 weight

**Spacing**:
- **Base Unit**: 8px
- **Component Padding**: 16px (2 units)
- **Section Margin**: 24px (3 units)
- **Page Margin**: 32px (4 units)

### Workflow Stepper

```
┌─────────────────────────────────────────────────────────────────┐
│  [1] Job URL  →  [2] Profile  →  [3] Model  →  [4] Generate  →  │
│                                                                   │
│  [5] Push to GitHub  →  [6] Refine                              │
└─────────────────────────────────────────────────────────────────┘
```

**States**:
- **Active**: Bold text, accent color underline
- **Completed**: Checkmark icon, gray text
- **Pending**: Gray text, no icon
- **Error**: Red text, error icon

### Component Layout

**Step 1: Job URL Input**
```
┌─────────────────────────────────────────────┐
│ Enter Job Listing URL                       │
│ ┌─────────────────────────────────────────┐ │
│ │ https://...                             │ │
│ └─────────────────────────────────────────┘ │
│                                             │
│ [Scrape Job Description]                    │
│                                             │
│ Status: Ready to scrape                     │
└─────────────────────────────────────────────┘
```


**Step 2: Profile Upload**
```
┌─────────────────────────────────────────────┐
│ Upload Your Profile                         │
│                                             │
│ ┌─────────────────────────────────────────┐ │
│ │  Drag & drop files here                 │ │
│ │  or click to browse                     │ │
│ │                                         │ │
│ │  Supported: .txt, .md, .pdf (max 10MB) │ │
│ └─────────────────────────────────────────┘ │
│                                             │
│ Uploaded Files:                             │
│ • resume_sample.pdf (2.3 MB)               │
│ • career_stories.md (45 KB)                │
│                                             │
│ Detected Sections:                          │
│ Work Experience, Education, Skills          │
└─────────────────────────────────────────────┘
```

**Step 3: Model Selection**
```
┌─────────────────────────────────────────────┐
│ Select AI Model                             │
│                                             │
│ Provider: [OpenAI ▼]                        │
│ Model:    [GPT-4o ▼]                        │
│                                             │
│ API Key:  [••••••••••••••••]                │
│           ☐ Save to .env                    │
│                                             │
│ [Test Connection]                           │
│ ✓ Connected successfully                    │
└─────────────────────────────────────────────┘
```


**Step 4: Generate CV**
```
┌─────────────────────────────────────────────┐
│ Generate CV                                 │
│                                             │
│ Job: Senior Software Engineer               │
│ Company: Acme Corp                          │
│                                             │
│ [Generate LaTeX CV]                         │
│                                             │
│ ⟳ Generating... (15s elapsed)              │
│                                             │
│ Preview:                                    │
│ ┌─────────────────────────────────────────┐ │
│ │ # Contact Information                   │ │
│ │ # Professional Summary                  │ │
│ │ # Work Experience                       │ │
│ │   - Software Engineer at XYZ (2020-...)│ │
│ │ # Education                             │ │
│ │ # Skills                                │ │
│ └─────────────────────────────────────────┘ │
└─────────────────────────────────────────────┘
```

**Step 5: Push to GitHub**
```
┌─────────────────────────────────────────────┐
│ Push to GitHub / Overleaf                   │
│                                             │
│ Repository: github.com/user/cv-overleaf    │
│ Branch: main                                │
│                                             │
│ [Push to GitHub]                            │
│                                             │
│ ✓ Pushed successfully                       │
│   Commit: cv: update for Senior Software... │
│   SHA: a1b2c3d                              │
│                                             │
│ [Open in Overleaf →]                        │
│                                             │
│ Does the CV need changes?                   │
│ [Yes, refine it] [No, it's final]          │
└─────────────────────────────────────────────┘
```


**Step 6: Chat Refinement**
```
┌─────────────────────────────────────────────┐
│ Refine Your CV                              │
│                                             │
│ Chat History:                               │
│ ┌─────────────────────────────────────────┐ │
│ │ You: Add more details about my Python  │ │
│ │      experience                         │ │
│ │                                         │ │
│ │ AI:  I've expanded the Python section  │ │
│ │      to include Django and FastAPI...  │ │
│ │                                         │ │
│ │      [View Diff] [Accept Changes]      │ │
│ └─────────────────────────────────────────┘ │
│                                             │
│ ┌─────────────────────────────────────────┐ │
│ │ Type your message...                    │ │
│ └─────────────────────────────────────────┘ │
│ [Send]                                      │
│                                             │
│ Auto-push enabled: Changes will be pushed  │
│ to GitHub automatically after acceptance.   │
└─────────────────────────────────────────────┘
```

### Responsive Breakpoints

- **Desktop Large**: 2560px - 1920px (full width, max 1400px container)
- **Desktop**: 1920px - 1280px (full width, max 1200px container)
- **Laptop**: 1280px - 1024px (full width, max 1000px container)
- **Minimum**: 1024px (enforced minimum)

---

## Security Considerations


### Credential Management

**API Keys**:
- **Storage**: `.env` file (gitignored) or session memory only
- **Transmission**: HTTPS only; never logged or displayed
- **Scope**: Minimum required permissions (OpenAI: API access, GitHub: `repo` scope)
- **Rotation**: User-managed; app prompts for re-entry on auth failure

**GitHub Token**:
- **Storage**: `.env` file (gitignored)
- **Scope**: `repo` (read/write access to repositories)
- **Usage**: Git operations only; never exposed to frontend
- **Validation**: Test push to verify token before storing

**Session Security**:
- **In-Memory Only**: API keys entered in UI stored in session, cleared on reload
- **No Persistence**: Session data never written to disk unless user confirms .env write
- **Frontend Isolation**: API keys never sent to frontend; all AI calls proxied through backend

### Data Privacy

**User Profile Content**:
- **Local Only**: Never transmitted to external services except AI providers
- **AI Provider**: Sent only during CV generation and chat refinement
- **LangSmith**: Redacted in traces (length only, not content)
- **No Cloud Storage**: All data remains on user's machine


**Job Description Content**:
- **Public Data**: Assumed to be publicly accessible job listings
- **No Redaction**: Included in LangSmith traces
- **Local Storage**: Stored in `./runtime/current_job.json`

**Generated CV**:
- **User Artifact**: Considered user's output, not sensitive input
- **GitHub**: Pushed to user's repository (user controls visibility)
- **LangSmith**: Included in traces as output artifact
- **Local Archive**: Stored in `./output/cvs/`

### Input Validation

**Job URL**:
- **Format**: Valid HTTP/HTTPS URL
- **Timeout**: 30 seconds maximum
- **Error Handling**: Descriptive messages for network, auth, timeout errors

**Profile Files**:
- **Size Limit**: 10 MB per file
- **Format Validation**: MIME type and extension check
- **Content Sanitization**: No code execution; text extraction only

**LaTeX Output**:
- **Package Whitelist**: Only standard LaTeX packages allowed
- **No Shell Commands**: Template prohibits `\write18` and similar
- **Compilation Safety**: User compiles on Overleaf (sandboxed environment)


### Network Security

**HTTPS Enforcement**:
- **API Calls**: All external API calls use HTTPS
- **GitHub**: Git operations over HTTPS with token authentication
- **Custom Endpoints**: User-provided URLs validated for HTTPS

**CORS Configuration**:
- **Backend**: Restrict CORS to frontend origin only
- **Development**: `localhost:3000` allowed
- **Production**: User-configured domain only

**Rate Limiting**:
- **AI Provider**: Respect provider rate limits; implement exponential backoff
- **GitHub**: Max 1 push per 5 seconds to prevent abuse
- **Scraping**: Max 1 scrape per 10 seconds

---

## Error Handling

### Error Categories

**1. Network Errors**:
- **Scraping Timeout**: "Job listing page took too long to load (>30s). Please try again."
- **AI Provider Unreachable**: "Cannot connect to {provider}. Check your internet connection and API key."
- **GitHub Push Failed**: "Failed to push to GitHub: {error_type}. [Download CV Locally]"


**2. Authentication Errors**:
- **Job Site Login Required**: "This page requires login. Please log in to {domain} in Chrome first, then try again."
- **Invalid API Key**: "API key for {provider} is invalid. Please check your key and try again."
- **GitHub Auth Failed**: "GitHub authentication failed. Verify your personal access token has 'repo' scope."

**3. Validation Errors**:
- **Invalid URL**: "Please enter a valid HTTP or HTTPS URL."
- **File Too Large**: "File {filename} exceeds 10 MB limit. Please use a smaller file."
- **Unsupported Format**: "File {filename} format not supported. Use .txt, .md, or .pdf."

**4. Generation Errors**:
- **AI Timeout**: "CV generation timed out after 60 seconds. [Retry]"
- **Incomplete Response**: "AI returned incomplete CV. [Retry with different model]"
- **LaTeX Invalid**: "Generated LaTeX has syntax errors. [Retry] [Download anyway]"

**5. Pipeline Errors**:
- **Step Failure**: "Step {step_name} failed: {reason}. [Retry Step] [Start Over]"
- **State Corruption**: "Session state is invalid. [Reset Session]"

### Error Recovery

**Retry Strategy**:
- **Automatic**: Network errors with exponential backoff (3 attempts)
- **Manual**: User-initiated retry button for all other errors
- **Step-Level**: Retry individual pipeline steps without restarting entire workflow


**Fallback Options**:
- **GitHub Push Failure**: Offer local download of LaTeX CV
- **AI Provider Down**: Suggest switching to alternative provider
- **Scraping Failure**: Allow manual paste of job description

**Error Logging**:
- **LangSmith**: All errors captured in trace spans with full context
- **Local Logs**: Error details written to `./logs/error.log` with timestamp
- **User Display**: Simplified, actionable error messages in UI

---

## Testing Strategy

### Unit Testing

**Backend Components**:
- **Job Scraper**: Mock Playwright responses; test extraction logic
- **Profile Parser**: Test file parsing for each supported format
- **CV Generator**: Mock AI responses; test prompt construction
- **GitHub Integrator**: Mock Git operations; test commit message formatting
- **Configuration**: Test .env loading and environment variable precedence

**Frontend Components**:
- **Workflow Stepper**: Test state transitions and visual indicators
- **Model Selector**: Test provider switching and model discovery
- **Chat Interface**: Test message rendering and diff display
- **File Upload**: Test drag-and-drop, validation, and error display


### Integration Testing

**LangChain Pipeline**:
- **End-to-End Flow**: Test complete pipeline with mocked external services
- **State Passing**: Verify state correctly flows between chains
- **Error Propagation**: Test error handling at each pipeline step
- **Memory Persistence**: Verify chat history maintained across turns

**External Services**:
- **AI Providers**: Test with real API calls (rate-limited test suite)
- **GitHub**: Test push operations to test repository
- **Ollama**: Test local model discovery and invocation
- **LangSmith**: Verify traces captured correctly

### Snapshot Testing

**LaTeX Templates**:
- **Template Rendering**: Snapshot test for CV template structure
- **Section Ordering**: Verify sections appear in correct order
- **ATS Compliance**: Verify single-column layout, no tables

**UI Components**:
- **Visual Regression**: Snapshot tests for each workflow step
- **Responsive Layout**: Test at each breakpoint (1024px, 1280px, 1920px)
- **Error States**: Snapshot test for each error message display


### Manual Testing

**Browser Compatibility**:
- Chrome (primary), Firefox, Safari, Edge
- Test on macOS, Linux, Windows

**Workflow Testing**:
- Complete workflow with real job listings
- Test session reset and state clearing
- Test multiple refinement iterations
- Verify Overleaf sync after GitHub push

**Security Testing**:
- Verify API keys never logged or displayed
- Test .env file permissions (should be 600)
- Verify sensitive data redacted in LangSmith traces
- Test with invalid/expired credentials

### Performance Testing

**Scraping Performance**:
- Target: <5 seconds for typical job listing page
- Test with slow-loading pages (timeout at 30s)

**CV Generation Performance**:
- Target: <30 seconds for typical CV (varies by AI provider)
- Timeout: 60 seconds

**GitHub Push Performance**:
- Target: <10 seconds for typical push
- Test with large CV files (edge case)

**UI Responsiveness**:
- All interactions <100ms response time
- Loading indicators for operations >500ms


---

## Property-Based Testing Assessment

**Property-based testing (PBT) is NOT applicable to this feature.**

### Rationale

This application is primarily composed of:

1. **External Service Integrations**:
   - Web scraping via Playwright (external websites)
   - AI provider API calls (OpenAI, Anthropic, Ollama)
   - GitHub API operations
   - These test external service behavior, not our code's logic
   - Behavior doesn't vary meaningfully with input in a way that PBT would catch
   - High cost for repeated execution (100+ iterations)

2. **I/O Operations**:
   - File parsing (PDF, Markdown, text)
   - File system operations (reading/writing runtime and output files)
   - Git operations (clone, commit, push)
   - These are side-effect operations with no return value to assert properties on

3. **UI Rendering**:
   - React components for workflow steps
   - Visual layout and responsiveness
   - Better tested with snapshot tests and visual regression testing

4. **Configuration Management**:
   - .env file loading
   - Environment variable precedence
   - Better tested with example-based unit tests

5. **Workflow Orchestration**:
   - LangChain pipeline state management
   - Better tested with integration tests using mocked services


### Alternative Testing Strategies

Instead of property-based testing, this feature will use:

**1. Example-Based Unit Tests**:
- Test specific scenarios with concrete examples
- Mock external services (AI providers, GitHub, Playwright)
- Test error handling paths
- Test configuration loading logic

**2. Integration Tests**:
- Test LangChain pipeline with mocked external services
- Test end-to-end workflow with test data
- Verify state passing between pipeline steps
- Test with real AI providers (rate-limited test suite)

**3. Snapshot Tests**:
- LaTeX template structure
- UI component rendering
- Error message displays

**4. Manual Testing**:
- Real job listings and profile files
- Multiple AI providers
- GitHub push to test repository
- Overleaf sync verification

**5. Schema Validation**:
- Pydantic models for data validation
- Configuration schema validation
- API response validation

This testing approach is more appropriate for a feature that primarily orchestrates external services and manages I/O operations rather than implementing pure business logic with universal properties.


---

## Development Workflow

### Setup

**Prerequisites**:
- Python 3.10+
- Node.js 18+
- Google Chrome installed
- Git installed

**Backend Setup**:
```bash
cd backend
python -m venv venv
source venv/bin/activate  # or `venv\Scripts\activate` on Windows
pip install -r requirements.txt
cp ../.env.example ../.env
# Edit .env with your credentials
uvicorn app.main:app --reload
```

**Frontend Setup**:
```bash
cd frontend
npm install
npm run dev
```

### Configuration

**Required .env Variables**:
```bash
# At least one AI provider
OPENAI_API_KEY=sk-...
# OR
ANTHROPIC_API_KEY=sk-ant-...
# OR use Ollama (no key needed)

# GitHub integration
GITHUB_TOKEN=ghp_...
GITHUB_REPO_URL=https://github.com/username/cv-overleaf
GITHUB_BRANCH=main

# Optional: Overleaf project URL for quick access
OVERLEAF_PROJECT_URL=https://www.overleaf.com/project/...

# Optional: LangSmith tracing
LANGCHAIN_TRACING_V2=true
LANGCHAIN_API_KEY=ls__...
LANGCHAIN_PROJECT=ai-cv-builder
```


### Development Commands

**Backend**:
```bash
# Run development server
uvicorn app.main:app --reload --port 8000

# Run tests
pytest tests/ -v

# Run tests with coverage
pytest tests/ --cov=app --cov-report=html

# Format code
black app/ tests/
isort app/ tests/

# Lint
flake8 app/ tests/
mypy app/
```

**Frontend**:
```bash
# Run development server
npm run dev

# Build for production
npm run build

# Run tests
npm test

# Run tests with coverage
npm test -- --coverage

# Lint
npm run lint

# Format
npm run format
```

### Git Workflow

**Branch Strategy**:
- `main`: Production-ready code
- `develop`: Integration branch
- `feature/*`: Feature branches
- `bugfix/*`: Bug fix branches

**Commit Convention**:
```
type(scope): description

Types: feat, fix, docs, style, refactor, test, chore
Scopes: scraper, generator, chat, github, ui, config, pipeline
```


---

## Deployment

### Local Deployment

**Single-User Setup**:
- Run backend and frontend locally
- Store all data on local filesystem
- No external hosting required

**Docker Deployment** (Optional):
```dockerfile
# Backend Dockerfile
FROM python:3.10-slim
WORKDIR /app
COPY backend/requirements.txt .
RUN pip install -r requirements.txt
COPY backend/ .
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]

# Frontend Dockerfile
FROM node:18-alpine
WORKDIR /app
COPY frontend/package*.json .
RUN npm install
COPY frontend/ .
RUN npm run build
CMD ["npm", "run", "preview"]
```

**Docker Compose**:
```yaml
version: '3.8'
services:
  backend:
    build: ./backend
    ports:
      - "8000:8000"
    volumes:
      - ./runtime:/app/runtime
      - ./output:/app/output
    env_file:
      - .env
  
  frontend:
    build: ./frontend
    ports:
      - "3000:3000"
    depends_on:
      - backend
```


### Production Considerations

**Not Recommended for Multi-User Deployment**:
- Single active session model designed for personal use
- No user authentication or multi-tenancy
- Credentials stored in .env (not suitable for shared hosting)
- Chrome profile access requires local machine

**If Multi-User Deployment Needed**:
- Add user authentication (OAuth, JWT)
- Implement per-user session isolation
- Use database for session storage (PostgreSQL, MongoDB)
- Implement user-specific credential management (encrypted storage)
- Add rate limiting per user
- Implement job queue for CV generation (Celery, RQ)
- Use headless Chrome in container (not user's local profile)

---

## Future Enhancements

### Phase 2 Features

1. **Multiple Job Management**:
   - Track multiple jobs simultaneously
   - Job history browser
   - Compare CVs across jobs

2. **Template Library**:
   - Multiple LaTeX templates
   - User-customizable templates
   - Template preview before generation

3. **Advanced AI Features**:
   - Cover letter generation
   - Interview preparation questions
   - Job description analysis and matching score

4. **Collaboration**:
   - Share CV with reviewers
   - Comment and suggestion system
   - Version control with rollback

5. **Analytics**:
   - Track application success rates
   - CV effectiveness metrics
   - A/B testing different CV versions


### Technical Debt and Improvements

1. **Scraping Robustness**:
   - Implement site-specific extractors for major job boards
   - Add fallback to LLM-based extraction when structure detection fails
   - Cache scraped job descriptions

2. **LaTeX Validation**:
   - Add pre-compilation validation using `lacheck` or similar
   - Provide inline LaTeX error highlighting
   - Suggest fixes for common LaTeX errors

3. **Offline Mode**:
   - Support fully offline operation with Ollama
   - Cache AI responses for common patterns
   - Offline-first architecture

4. **Performance Optimization**:
   - Implement streaming for AI responses
   - Parallel processing for multi-file profile parsing
   - Lazy loading for UI components

5. **Accessibility**:
   - Full keyboard navigation
   - Screen reader support
   - WCAG 2.1 AA compliance

---

## Appendix

### LaTeX Template Structure

```latex
\documentclass[11pt,a4paper]{article}
\usepackage[utf8]{inputenc}
\usepackage[T1]{fontenc}
\usepackage{geometry}
\usepackage{enumitem}
\usepackage{hyperref}

\geometry{margin=1in}
\setlist{nosep}
\pagestyle{empty}

\begin{document}

% Contact Information
\begin{center}
{\Large \textbf{{{NAME}}}} \\
{{EMAIL}} | {{PHONE}} | {{LOCATION}} \\
{{LINKEDIN}} | {{GITHUB}}
\end{center}

% Professional Summary
\section*{Professional Summary}
{{SUMMARY}}

% Work Experience
\section*{Work Experience}
{{WORK_EXPERIENCE}}

% Education
\section*{Education}
{{EDUCATION}}

% Skills
\section*{Skills}
{{SKILLS}}

% Optional: Certifications
{{CERTIFICATIONS}}

% Optional: Projects
{{PROJECTS}}

\end{document}
```


### API Endpoints

**Backend REST API**:

```
POST /api/scrape
Body: { "job_url": string }
Response: { "job_description": JobDescription }

POST /api/parse-profile
Body: FormData with files
Response: { "user_profile": string, "sections": string[] }

POST /api/generate-cv
Body: { "job_description": JobDescription, "user_profile": string, "model_config": ModelConfig }
Response: { "latex_cv": string, "filename": string }

POST /api/chat
Body: { "message": string, "latex_cv": string, "session_id": string }
Response: { "response": string, "proposed_changes": dict }

POST /api/accept-changes
Body: { "latex_cv": string, "session_id": string }
Response: { "updated_cv": string }

POST /api/push-github
Body: { "latex_cv": string, "job_title": string, "company": string }
Response: { "success": bool, "commit_sha": string, "message": string }

GET /api/models
Query: { "provider": string, "base_url"?: string, "api_key"?: string }
Response: { "models": string[] }

POST /api/reset-session
Response: { "success": bool }

GET /api/session
Response: { "session": ActiveSession }

POST /api/config
Body: { "key": string, "value": string, "persist": bool }
Response: { "success": bool }
```


### Dependencies

**Backend (Python)**:
```
fastapi==0.104.1
uvicorn[standard]==0.24.0
langchain==0.1.0
langchain-openai==0.0.2
langchain-anthropic==0.0.1
langchain-community==0.0.10
langsmith==0.0.70
playwright==1.40.0
gitpython==3.1.40
pydantic==2.5.0
python-dotenv==1.0.0
pypdf2==3.0.1
pdfplumber==0.10.3
httpx==0.25.2
```

**Frontend (Node.js)**:
```json
{
  "dependencies": {
    "react": "^18.2.0",
    "react-dom": "^18.2.0",
    "typescript": "^5.3.0",
    "axios": "^1.6.0",
    "react-router-dom": "^6.20.0",
    "diff": "^5.1.0"
  },
  "devDependencies": {
    "@types/react": "^18.2.0",
    "@types/react-dom": "^18.2.0",
    "vite": "^5.0.0",
    "tailwindcss": "^3.3.0",
    "eslint": "^8.55.0",
    "prettier": "^3.1.0"
  }
}
```

---

## Summary

This design document provides a comprehensive technical blueprint for the AI CV Builder application. The system leverages LangChain for workflow orchestration, supports multiple AI providers, integrates with GitHub and Overleaf, and provides a clean, minimal UI for an efficient CV generation experience.

Key architectural decisions:
- **LangChain-first**: All workflow logic as composable chains
- **Single session model**: One job at a time, complete state clearing
- **GitHub-only Overleaf integration**: No browser automation
- **Provider-agnostic AI**: Easy switching between OpenAI, Anthropic, Ollama, custom
- **Full observability**: LangSmith tracing for every operation
- **Security-focused**: Credential management, data privacy, input validation

The testing strategy emphasizes example-based unit tests, integration tests, and snapshot tests rather than property-based testing, as the feature primarily orchestrates external services and manages I/O operations.
