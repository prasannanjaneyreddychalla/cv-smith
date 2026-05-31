"""GitHub push LangChain component"""

from typing import Any, Dict
from langchain_core.runnables import Runnable

from ..utils.git_operations import push_to_github
from ..config import config


class GitHubPushChain(Runnable):
    """LangChain runnable for GitHub push operations"""
    
    def __init__(self, repo_url: str = None, branch: str = None, token: str = None):
        self._repo_url = repo_url or config.github_repo_url
        self._branch = branch or config.github_branch
        self._token = token or config.github_token
    
    def invoke(self, input: Dict[str, Any], config_obj: Any = None) -> Dict[str, Any]:
        """
        Push LaTeX CV to GitHub repository.
        
        Args:
            input: Dictionary with latex_cv, job_title, company
            config_obj: Optional run configuration
        
        Returns:
            Dictionary with push_success, remote_sha, commit_message, and original input
        """
        latex_cv = input.get("latex_cv")
        job_title = input.get("job_title", "Position")
        company = input.get("company", "Company")
        
        if not latex_cv:
            return {
                **input,
                "push_success": False,
                "error": "No LaTeX CV provided"
            }
        
        if not self._repo_url or not self._token:
            return {
                **input,
                "push_success": False,
                "error": "GitHub repository URL or token not configured"
            }
        
        # Extract CV content
        if hasattr(latex_cv, 'content'):
            cv_content = latex_cv.content
            filename = latex_cv.filename
        else:
            cv_content = str(latex_cv)
            filename = "cv.tex"
        
        # Generate commit message
        commit_message = f"cv: update for {job_title} at {company}"
        
        # Push to GitHub
        success, remote_sha, error = push_to_github(
            latex_content=cv_content,
            filename=filename,
            commit_message=commit_message,
            repo_url=self._repo_url,
            branch=self._branch,
            token=self._token
        )
        
        if success:
            return {
                **input,
                "push_success": True,
                "remote_sha": remote_sha,
                "commit_message": commit_message,
                "error": None
            }
        else:
            return {
                **input,
                "push_success": False,
                "remote_sha": None,
                "commit_message": commit_message,
                "error": error
            }
