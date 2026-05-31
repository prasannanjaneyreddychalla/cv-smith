"""Configuration management for AI CV Builder"""

import os
from typing import Optional
from pydantic import BaseModel, Field
from dotenv import load_dotenv

# Load .env file (shell environment variables take precedence)
load_dotenv()


class AppConfiguration(BaseModel):
    """Application configuration from .env and environment variables"""
    
    # AI Provider Settings
    openai_api_key: Optional[str] = Field(default=None, description="OpenAI API key")
    anthropic_api_key: Optional[str] = Field(default=None, description="Anthropic API key")
    custom_endpoint_url: Optional[str] = Field(default=None, description="Custom OpenAI-compatible endpoint URL")
    custom_endpoint_api_key: Optional[str] = Field(default=None, description="Custom endpoint API key")
    custom_model_name: Optional[str] = Field(default=None, description="Custom model name")
    
    # GitHub Settings
    github_token: Optional[str] = Field(default=None, description="GitHub personal access token")
    github_repo_url: Optional[str] = Field(default=None, description="GitHub repository URL")
    github_branch: str = Field(default="main", description="GitHub branch name")
    
    # Overleaf Settings
    overleaf_project_url: Optional[str] = Field(default=None, description="Overleaf project URL")
    
    # LangSmith Settings
    langchain_tracing_v2: bool = Field(default=False, description="Enable LangSmith tracing")
    langchain_api_key: Optional[str] = Field(default=None, description="LangSmith API key")
    langchain_project: Optional[str] = Field(default=None, description="LangSmith project name")
    langchain_endpoint: Optional[str] = Field(default=None, description="LangSmith endpoint (for self-hosted)")
    
    # File Paths
    runtime_dir: str = Field(default="./runtime", description="Runtime directory path")
    output_dir: str = Field(default="./output/cvs", description="Output directory path")
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


def load_configuration() -> AppConfiguration:
    """
    Load configuration from .env file and environment variables.
    Shell environment variables take precedence over .env file values.
    """
    return AppConfiguration(
        # AI Provider Settings
        openai_api_key=os.getenv("OPENAI_API_KEY"),
        anthropic_api_key=os.getenv("ANTHROPIC_API_KEY"),
        custom_endpoint_url=os.getenv("CUSTOM_API_BASE_URL"),
        custom_endpoint_api_key=os.getenv("CUSTOM_API_KEY"),
        custom_model_name=os.getenv("CUSTOM_MODEL_NAME"),
        
        # GitHub Settings
        github_token=os.getenv("GITHUB_TOKEN"),
        github_repo_url=os.getenv("GITHUB_REPO_URL"),
        github_branch=os.getenv("GITHUB_BRANCH", "main"),
        
        # Overleaf Settings
        overleaf_project_url=os.getenv("OVERLEAF_PROJECT_URL"),
        
        # LangSmith Settings
        langchain_tracing_v2=os.getenv("LANGCHAIN_TRACING_V2", "false").lower() == "true",
        langchain_api_key=os.getenv("LANGCHAIN_API_KEY"),
        langchain_project=os.getenv("LANGCHAIN_PROJECT"),
        langchain_endpoint=os.getenv("LANGCHAIN_ENDPOINT"),
        
        # File Paths
        runtime_dir=os.getenv("RUNTIME_DIR", "./runtime"),
        output_dir=os.getenv("OUTPUT_DIR", "./output/cvs"),
    )


# Global configuration instance
config = load_configuration()
