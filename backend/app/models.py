"""Pydantic data models for AI CV Builder"""

from datetime import datetime
from typing import List, Optional, TypedDict
from pydantic import BaseModel, Field
import uuid


class JobDescription(BaseModel):
    """Structured job description data"""
    title: str = Field(..., description="Job title")
    company: str = Field(..., description="Company name")
    responsibilities: List[str] = Field(default_factory=list, description="Job responsibilities")
    required_qualifications: List[str] = Field(default_factory=list, description="Required qualifications")
    preferred_qualifications: List[str] = Field(default_factory=list, description="Preferred qualifications")
    raw_text: str = Field(..., description="Full raw text from job listing")
    scraped_at: datetime = Field(default_factory=datetime.now, description="Timestamp when scraped")


class UserProfile(BaseModel):
    """Parsed user profile data"""
    raw_content: str = Field(..., description="Combined raw content from all profile files")
    sections: List[str] = Field(default_factory=list, description="Detected sections (e.g., work experience, education)")
    file_names: List[str] = Field(default_factory=list, description="Names of uploaded files")
    parsed_at: datetime = Field(default_factory=datetime.now, description="Timestamp when parsed")


class LaTeXCV(BaseModel):
    """Generated LaTeX CV"""
    content: str = Field(..., description="LaTeX source code")
    filename: str = Field(..., description="Generated filename")
    job_title: str = Field(..., description="Job title this CV is tailored for")
    company: str = Field(..., description="Company this CV is tailored for")
    generated_at: datetime = Field(default_factory=datetime.now, description="Timestamp when generated")
    version: int = Field(default=1, description="Version number (increments with each chat refinement)")


class ActiveSession(BaseModel):
    """Single active job session state"""
    session_id: str = Field(..., description="Unique session identifier")
    job_description: Optional[JobDescription] = Field(default=None, description="Current job description")
    user_profile: Optional[UserProfile] = Field(default=None, description="Current user profile")
    latex_cv: Optional[LaTeXCV] = Field(default=None, description="Current LaTeX CV")
    chat_history: List[dict] = Field(default_factory=list, description="Chat conversation history")
    created_at: datetime = Field(default_factory=datetime.now, description="Session creation timestamp")
    updated_at: datetime = Field(default_factory=datetime.now, description="Last update timestamp")


class PipelineState(TypedDict, total=False):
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


# Profile Management Models

class ContactInfo(BaseModel):
    """Contact information"""
    email: str = Field(..., description="Email address")
    phone: Optional[str] = Field(default=None, description="Phone number")
    linkedin: Optional[str] = Field(default=None, description="LinkedIn profile URL")
    github: Optional[str] = Field(default=None, description="GitHub profile URL")
    website: Optional[str] = Field(default=None, description="Personal website URL")


class CommonDetails(BaseModel):
    """Details common across all profiles"""
    contact_info: ContactInfo
    personal_story: str = Field(..., description="Brief personal narrative")
    achievements: List[str] = Field(default_factory=list, description="Key achievements")


class DomainContent(BaseModel):
    """Domain-specific profile content"""
    skills: List[str] = Field(default_factory=list, description="Technical and soft skills")
    experience: str = Field(..., description="Work experience narrative")
    projects: str = Field(default="", description="Notable projects")
    education: str = Field(..., description="Educational background")
    certifications: List[str] = Field(default_factory=list, description="Certifications")


class Profile(BaseModel):
    """Complete user profile"""
    id: str = Field(default_factory=lambda: str(uuid.uuid4()), description="Unique profile ID")
    name: str = Field(..., description="Profile name (e.g., 'Software Engineering Profile')")
    specialization: str = Field(..., description="Domain specialization")
    common_details: CommonDetails
    domain_content: DomainContent
    created_at: datetime = Field(default_factory=datetime.now, description="Creation timestamp")
    updated_at: datetime = Field(default_factory=datetime.now, description="Last update timestamp")


class ProfileSummary(BaseModel):
    """Lightweight profile summary for listing and selection"""
    id: str
    name: str
    specialization: str
    key_skills: List[str] = Field(default_factory=list, description="Top 5-10 skills")
    created_at: datetime
    updated_at: datetime


class ProfileSelectionResult(BaseModel):
    """Result of AI profile selection"""
    profile_id: str
    profile_name: str
    confidence_score: float = Field(..., ge=0.0, le=1.0, description="Confidence score 0.0-1.0")
    reasoning: str = Field(..., description="Explanation of selection")


# Settings Management Models

class ModelConfig(BaseModel):
    """AI model configuration"""
    provider: str = Field(..., description="openai, ollama, or custom")
    model_name: str = Field(..., description="Model name (e.g., gpt-4, llama2)")
    api_key: Optional[str] = Field(default=None, description="API key (optional)")
    base_url: Optional[str] = Field(default=None, description="Base URL for custom endpoints")


class GitHubConfig(BaseModel):
    """GitHub repository configuration"""
    repo_url: str = Field(..., description="GitHub repository URL")
    branch: str = Field(default="main", description="Branch name")
    token: Optional[str] = Field(default=None, description="GitHub token (optional)")


class Settings(BaseModel):
    """Application settings"""
    ai_model_config: ModelConfig
    auto_push_enabled: bool = Field(default=True, description="Enable automatic GitHub push")
    github_config: GitHubConfig
    last_updated: datetime = Field(default_factory=datetime.now, description="Last update timestamp")
