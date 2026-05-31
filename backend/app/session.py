"""Active session manager for single-job-at-a-time model"""

import json
import os
import uuid
from datetime import datetime
from typing import Optional
from pathlib import Path

from .models import ActiveSession, JobDescription, UserProfile, LaTeXCV
from .config import config


class SessionManager:
    """Singleton session manager to maintain single ActiveSession instance"""
    
    _instance: Optional['SessionManager'] = None
    _session: Optional[ActiveSession] = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        """Initialize session manager and ensure runtime directories exist"""
        self.runtime_dir = Path(config.runtime_dir)
        self.output_dir = Path(config.output_dir)
        
        # Ensure directories exist
        self.runtime_dir.mkdir(parents=True, exist_ok=True)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # Load existing session if available
        if not self._session:
            self._load_or_create_session()
    
    def _load_or_create_session(self) -> None:
        """Load existing session from runtime files or create new empty session"""
        job_file = self.runtime_dir / "current_job.json"
        
        if job_file.exists():
            # Load existing session
            try:
                with open(job_file, 'r') as f:
                    job_data = json.load(f)
                    job_desc = JobDescription(**job_data)
                
                self._session = ActiveSession(
                    session_id=str(uuid.uuid4()),
                    job_description=job_desc,
                    created_at=datetime.now(),
                    updated_at=datetime.now()
                )
            except Exception as e:
                print(f"Warning: Could not load existing session: {e}")
                self._session = self._create_empty_session()
        else:
            self._session = self._create_empty_session()
    
    def _create_empty_session(self) -> ActiveSession:
        """Create a new empty session"""
        return ActiveSession(
            session_id=str(uuid.uuid4()),
            created_at=datetime.now(),
            updated_at=datetime.now()
        )
    
    def get_session(self) -> ActiveSession:
        """Get the current active session"""
        if not self._session:
            self._session = self._create_empty_session()
        return self._session
    
    def has_active_job(self) -> bool:
        """Check if there's an active job in the session"""
        return self._session is not None and self._session.job_description is not None
    
    def reset_session(self) -> None:
        """
        Reset the active session - clear all state and delete runtime files.
        This is called when user confirms starting a new job.
        """
        # Delete runtime files
        job_file = self.runtime_dir / "current_job.json"
        cv_file = self.runtime_dir / "current_cv.tex"
        
        if job_file.exists():
            job_file.unlink()
        if cv_file.exists():
            cv_file.unlink()
        
        # Create new empty session
        self._session = self._create_empty_session()
    
    def save_job_description(self, job_desc: JobDescription) -> None:
        """Save job description to runtime file and update session"""
        # Update session
        if self._session:
            self._session.job_description = job_desc
            self._session.updated_at = datetime.now()
        
        # Persist to file
        job_file = self.runtime_dir / "current_job.json"
        with open(job_file, 'w') as f:
            json.dump(job_desc.dict(), f, indent=2, default=str)
    
    def save_user_profile(self, profile: UserProfile) -> None:
        """Save user profile to session (not persisted to disk)"""
        if self._session:
            self._session.user_profile = profile
            self._session.updated_at = datetime.now()
    
    def save_latex_cv(self, cv: LaTeXCV, save_permanent_copy: bool = True) -> None:
        """
        Save LaTeX CV to runtime file and optionally to permanent output directory.
        
        Args:
            cv: LaTeX CV to save
            save_permanent_copy: If True, also save to output/cvs/ with dated filename
        """
        # Update session
        if self._session:
            self._session.latex_cv = cv
            self._session.updated_at = datetime.now()
        
        # Save to runtime
        cv_file = self.runtime_dir / "current_cv.tex"
        with open(cv_file, 'w') as f:
            f.write(cv.content)
        
        # Save permanent copy if requested
        if save_permanent_copy:
            self._save_permanent_copy(cv)
    
    def _save_permanent_copy(self, cv: LaTeXCV) -> None:
        """Save permanent copy to output directory with collision handling"""
        # Generate base filename
        date_str = datetime.now().strftime("%Y-%m-%d")
        safe_company = self._sanitize_filename(cv.company)
        safe_title = self._sanitize_filename(cv.job_title)
        base_filename = f"{safe_company}_{safe_title}_{date_str}.tex"
        
        # Handle collisions with numeric suffix
        output_file = self.output_dir / base_filename
        counter = 2
        while output_file.exists():
            name_without_ext = base_filename.rsplit('.', 1)[0]
            output_file = self.output_dir / f"{name_without_ext}_{counter}.tex"
            counter += 1
        
        # Write file
        with open(output_file, 'w') as f:
            f.write(cv.content)
    
    def _sanitize_filename(self, text: str) -> str:
        """Sanitize text for use in filename"""
        # Replace spaces with hyphens
        text = text.replace(' ', '-')
        # Remove special characters
        allowed_chars = set('abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_')
        text = ''.join(c for c in text if c in allowed_chars)
        return text
    
    def update_chat_history(self, message: dict) -> None:
        """Add a message to chat history"""
        if self._session:
            self._session.chat_history.append(message)
            self._session.updated_at = datetime.now()
    
    def clear_chat_history(self) -> None:
        """Clear chat history (used when starting refinement loop)"""
        if self._session:
            self._session.chat_history = []
            self._session.updated_at = datetime.now()


# Global session manager instance
session_manager = SessionManager()
