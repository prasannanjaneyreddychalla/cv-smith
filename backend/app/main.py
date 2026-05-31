"""FastAPI main application with all endpoints"""

from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import List, Optional
import asyncio

from .config import config
from .tracing import configure_tracing
from .ai_provider import AIProviderFactory, discover_models
from .pipeline import CVBuilderPipeline
from .session import session_manager
from .utils.validation import (
    validate_job_url,
    validate_chat_message,
    validate_config_key,
    validate_provider_name,
    validate_model_name,
    sanitize_text_input,
    sanitize_filename
)

# Initialize FastAPI app
app = FastAPI(
    title="AI CV Builder API",
    description="Backend API for AI-powered CV generation with LangChain orchestration",
    version="0.1.0"
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:5174", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global pipeline instance
pipeline: Optional[CVBuilderPipeline] = None


@app.on_event("startup")
async def startup_event():
    """Initialize configuration and tracing on startup"""
    configure_tracing()
    print("✓ AI CV Builder API started")


@app.get("/")
async def root():
    """Health check endpoint"""
    return {"status": "ok", "message": "AI CV Builder API is running"}


@app.get("/health")
async def health():
    """Health check endpoint"""
    return {"status": "healthy"}


# Request/Response models
class ScrapeRequest(BaseModel):
    job_url: str


class GenerateRequest(BaseModel):
    provider: str
    model_name: str
    api_key: Optional[str] = None
    base_url: Optional[str] = None


class ChatRequest(BaseModel):
    message: str
    provider: str
    model_name: str
    api_key: Optional[str] = None
    base_url: Optional[str] = None


class AcceptChangesRequest(BaseModel):
    new_latex: str


class ConfigUpdateRequest(BaseModel):
    key: str
    value: str
    persist: bool = False


# Endpoints

@app.post("/api/scrape")
async def scrape_job(request: ScrapeRequest):
    """
    Scrape job listing from URL.
    Handles session reset if active job exists.
    Validates URL format and security (Requirement 1.4).
    """
    try:
        # Validate and sanitize URL
        job_url = sanitize_text_input(request.job_url, max_length=2048)
        is_valid, error_msg = validate_job_url(job_url)
        if not is_valid:
            raise HTTPException(status_code=400, detail=error_msg)
        
        # Check if active session exists
        if session_manager.has_active_job():
            return {
                "requires_reset": True,
                "error": "Active session exists. Please confirm reset to continue."
            }
        
        # Create temporary pipeline for scraping
        temp_pipeline = CVBuilderPipeline(llm=None)  # No LLM needed for scraping
        
        result = await temp_pipeline.scrape_job(job_url)
        
        if result.get("error"):
            return {"error": result["error"]}
        
        job_desc = result.get("job_description")
        
        # Return full job description structure matching frontend expectations
        return {
            "job_description": {
                "title": job_desc.title,
                "company": job_desc.company,
                "responsibilities": job_desc.responsibilities,
                "required_qualifications": job_desc.required_qualifications,
                "preferred_qualifications": job_desc.preferred_qualifications,
                "raw_text": job_desc.raw_text,
                "scraped_at": job_desc.scraped_at.isoformat()
            },
            "job_title": job_desc.title,
            "company": job_desc.company
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/profile/upload")
async def upload_profile(files: List[UploadFile] = File(...)):
    """
    Upload and parse user profile files.
    Validates file formats and sizes (Requirements 2.3, 2.4).
    """
    try:
        # Validate number of files
        if not files:
            raise HTTPException(status_code=400, detail="No files provided")
        
        if len(files) > 10:
            raise HTTPException(status_code=400, detail="Maximum 10 files allowed")
        
        # Read and validate files
        profile_files = []
        for file in files:
            # Sanitize filename
            safe_filename = sanitize_filename(file.filename or "unnamed_file")
            
            # Read content
            content = await file.read()
            
            profile_files.append({
                "filename": safe_filename,
                "content": content
            })
        
        # Create temporary pipeline for parsing
        # Validation happens inside parse_profile via file_parser.parse_file
        temp_pipeline = CVBuilderPipeline(llm=None)
        
        result = temp_pipeline.parse_profile(profile_files)
        
        if result.get("error"):
            raise HTTPException(status_code=400, detail=result["error"])
        
        return {
            "success": True,
            "sections": result.get("profile_sections", []),
            "file_count": len(profile_files)
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/generate")
async def generate_cv(request: GenerateRequest):
    """
    Generate LaTeX CV using AI.
    Validates provider and model names.
    """
    global pipeline
    
    try:
        # Validate provider
        is_valid, error_msg = validate_provider_name(request.provider)
        if not is_valid:
            raise HTTPException(status_code=400, detail=error_msg)
        
        # Validate model name
        is_valid, error_msg = validate_model_name(request.model_name)
        if not is_valid:
            raise HTTPException(status_code=400, detail=error_msg)
        
        # Sanitize optional inputs
        api_key = sanitize_text_input(request.api_key, max_length=500) if request.api_key else None
        base_url = sanitize_text_input(request.base_url, max_length=500) if request.base_url else None
        
        # Create LLM
        llm = AIProviderFactory.create_model(
            provider=request.provider,
            model_name=request.model_name,
            api_key=api_key,
            base_url=base_url
        )
        
        # Create pipeline
        pipeline = CVBuilderPipeline(llm)
        
        # Generate CV
        result = await pipeline.generate_cv()
        
        if result.get("error"):
            return {"error": result["error"]}
        
        latex_cv = result.get("latex_cv")
        
        # Return structure matching frontend expectations
        return {
            "latex_cv": latex_cv.content if latex_cv else None,
            "cv_filename": latex_cv.filename if latex_cv else None
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/push")
async def push_to_github():
    """Push CV to GitHub"""
    global pipeline
    
    if not pipeline:
        raise HTTPException(status_code=400, detail="No active pipeline. Generate CV first.")
    
    try:
        result = pipeline.push_to_github()
        
        if result.get("error"):
            raise HTTPException(status_code=400, detail=result["error"])
        
        return {
            "success": result.get("push_success", False),
            "commit_sha": result.get("remote_sha"),
            "overleaf_url": config.overleaf_project_url
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/chat")
async def chat_refine(request: ChatRequest):
    """
    Chat-based CV refinement.
    Validates and sanitizes chat messages.
    """
    global pipeline
    
    try:
        # Validate chat message
        is_valid, error_msg = validate_chat_message(request.message)
        if not is_valid:
            raise HTTPException(status_code=400, detail=error_msg)
        
        # Sanitize message
        safe_message = sanitize_text_input(request.message, max_length=10000)
        
        # Validate provider and model
        is_valid, error_msg = validate_provider_name(request.provider)
        if not is_valid:
            raise HTTPException(status_code=400, detail=error_msg)
        
        is_valid, error_msg = validate_model_name(request.model_name)
        if not is_valid:
            raise HTTPException(status_code=400, detail=error_msg)
        
        # Sanitize optional inputs
        api_key = sanitize_text_input(request.api_key, max_length=500) if request.api_key else None
        base_url = sanitize_text_input(request.base_url, max_length=500) if request.base_url else None
        
        # Create or reuse pipeline
        if not pipeline:
            llm = AIProviderFactory.create_model(
                provider=request.provider,
                model_name=request.model_name,
                api_key=api_key,
                base_url=base_url
            )
            pipeline = CVBuilderPipeline(llm)
        
        result = await pipeline.refine_cv(safe_message)
        
        if result.get("error"):
            raise HTTPException(status_code=400, detail=result["error"])
        
        proposed_changes = result.get("proposed_changes", {})
        
        return {
            "success": True,
            "response": result.get("chat_response"),
            "has_changes": proposed_changes.get("has_changes", False),
            "new_latex": proposed_changes.get("new_latex") if proposed_changes.get("has_changes") else None
        }
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/accept-changes")
async def accept_changes(request: AcceptChangesRequest):
    """Accept chat-proposed changes and auto-push to GitHub"""
    global pipeline
    
    if not pipeline:
        raise HTTPException(status_code=400, detail="No active pipeline")
    
    try:
        # Accept changes
        result = pipeline.accept_changes(request.new_latex)
        
        if result.get("error"):
            raise HTTPException(status_code=400, detail=result["error"])
        
        # Auto-push to GitHub
        push_result = await pipeline.auto_push_after_refinement()
        
        return {
            "success": True,
            "push_success": push_result.get("push_success", False),
            "commit_sha": push_result.get("remote_sha")
        }
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/models/{provider}")
async def get_models(provider: str, base_url: Optional[str] = None, api_key: Optional[str] = None):
    """Discover available models for a provider"""
    try:
        models = await discover_models(provider, base_url, api_key)
        return {"models": models}
    
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/config")
async def get_config():
    """Get non-sensitive configuration"""
    return {
        "github_repo_url": config.github_repo_url,
        "github_branch": config.github_branch,
        "overleaf_project_url": config.overleaf_project_url,
        "has_github_token": bool(config.github_token),
        "has_openai_key": bool(config.openai_api_key),
        "has_anthropic_key": bool(config.anthropic_api_key),
        "langsmith_enabled": config.langchain_tracing_v2
    }


@app.post("/api/config")
async def update_config(request: ConfigUpdateRequest):
    """
    Update configuration (runtime only, .env persistence not implemented yet).
    Validates configuration keys and values.
    """
    try:
        # Validate config key
        is_valid, error_msg = validate_config_key(request.key)
        if not is_valid:
            raise HTTPException(status_code=400, detail=error_msg)
        
        # Sanitize value
        safe_value = sanitize_text_input(request.value, max_length=1000)
        
        # This would update config and optionally write to .env
        # For now, just return success
        return {"success": True, "message": "Config update not fully implemented yet"}
    
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/reset")
async def reset_session():
    """Reset active session"""
    try:
        session_manager.reset_session()
        global pipeline
        pipeline = None
        return {"success": True}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/session")
async def get_session():
    """Get current session state"""
    session = session_manager.get_session()
    return {
        "session_id": session.session_id,
        "has_job": session.job_description is not None,
        "has_profile": session.user_profile is not None,
        "has_cv": session.latex_cv is not None,
        "chat_history_length": len(session.chat_history)
    }
