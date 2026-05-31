"""Git operations utilities for GitHub integration"""

import os
import tempfile
from pathlib import Path
from typing import Tuple, Optional
from git import Repo, GitCommandError


def push_to_github(
    latex_content: str,
    filename: str,
    commit_message: str,
    repo_url: str,
    branch: str,
    token: str
) -> Tuple[bool, Optional[str], Optional[str]]:
    """
    Push LaTeX CV to GitHub repository.
    
    Args:
        latex_content: LaTeX source code
        filename: Filename for the CV (e.g., "cv.tex")
        commit_message: Git commit message
        repo_url: GitHub repository URL (https://github.com/user/repo)
        branch: Branch name (e.g., "main")
        token: GitHub personal access token
    
    Returns:
        Tuple of (success, remote_sha, error_message)
        If successful: (True, commit_sha, None)
        If failed: (False, None, error_message)
    """
    temp_dir = None
    
    try:
        # Create temporary directory
        temp_dir = tempfile.mkdtemp()
        
        # Construct authenticated URL
        if repo_url.startswith("https://github.com/"):
            auth_url = repo_url.replace("https://", f"https://{token}@")
        else:
            return False, None, "Invalid GitHub repository URL. Must start with https://github.com/"
        
        # Clone or pull repository
        repo_path = Path(temp_dir) / "repo"
        
        try:
            # Try to clone
            repo = Repo.clone_from(auth_url, repo_path, branch=branch, depth=1)
        except GitCommandError as e:
            if "already exists" in str(e):
                # Directory exists, try to open and pull
                repo = Repo(repo_path)
                origin = repo.remote('origin')
                origin.pull(branch)
            else:
                return False, None, f"Failed to clone repository: {str(e)}"
        
        # Write CV file
        cv_file_path = repo_path / filename
        with open(cv_file_path, 'w', encoding='utf-8') as f:
            f.write(latex_content)
        
        # Stage file
        repo.index.add([filename])
        
        # Check if there are changes to commit
        if not repo.index.diff("HEAD"):
            # No changes, file is identical
            # Get current HEAD sha
            head_sha = repo.head.commit.hexsha
            return True, head_sha, None
        
        # Commit
        commit = repo.index.commit(commit_message)
        
        # Push to remote
        origin = repo.remote('origin')
        push_info = origin.push(branch)[0]
        
        # Verify push succeeded
        if push_info.flags & push_info.ERROR:
            return False, None, f"Push failed: {push_info.summary}"
        
        # Get remote SHA
        remote_sha = commit.hexsha
        
        return True, remote_sha, None
        
    except GitCommandError as e:
        error_msg = str(e)
        if "authentication failed" in error_msg.lower():
            return False, None, "GitHub authentication failed. Check your personal access token."
        elif "network" in error_msg.lower() or "connection" in error_msg.lower():
            return False, None, "Network error. Check your internet connection."
        elif "conflict" in error_msg.lower():
            return False, None, "Git conflict detected. The remote branch has changes that conflict with this push."
        else:
            return False, None, f"Git operation failed: {error_msg}"
    
    except Exception as e:
        return False, None, f"Unexpected error: {str(e)}"
    
    finally:
        # Cleanup temporary directory
        if temp_dir and os.path.exists(temp_dir):
            import shutil
            try:
                shutil.rmtree(temp_dir)
            except:
                pass  # Best effort cleanup
