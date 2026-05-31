"""Profile parser LangChain component"""

from typing import Any, Dict, List
from langchain_core.runnables import Runnable
from datetime import datetime

from ..utils.file_parser import parse_file, detect_sections
from ..models import UserProfile


class ProfileParserChain(Runnable):
    """LangChain runnable for profile parsing"""
    
    def __init__(self):
        pass
    
    def invoke(self, input: Dict[str, Any], config: Any = None) -> Dict[str, Any]:
        """
        Parse user profile files and aggregate into unified context.
        
        Args:
            input: Dictionary with 'profile_files' key containing list of file data
                   Each file should have: filename, content (bytes)
            config: Optional run configuration
        
        Returns:
            Dictionary with user_profile, profile_sections, and original input
        """
        profile_files = input.get("profile_files", [])
        
        if not profile_files:
            return {
                **input,
                "error": "No profile files provided"
            }
        
        # Parse all files
        parsed_contents = []
        file_names = []
        errors = []
        
        for file_data in profile_files:
            filename = file_data.get("filename", "unknown")
            content = file_data.get("content", b"")
            
            text, error = parse_file("", content, filename)
            
            if error:
                errors.append(error)
            else:
                parsed_contents.append(text)
                file_names.append(filename)
        
        # If all files failed, return error
        if not parsed_contents:
            return {
                **input,
                "error": "; ".join(errors) if errors else "Failed to parse any profile files"
            }
        
        # Combine all content
        unified_content = "\n\n---\n\n".join(parsed_contents)
        
        # Detect sections
        sections = detect_sections(unified_content)
        
        # Create UserProfile model
        user_profile = UserProfile(
            raw_content=unified_content,
            sections=sections,
            file_names=file_names,
            parsed_at=datetime.now()
        )
        
        return {
            **input,
            "user_profile": user_profile,
            "profile_sections": sections,
            "error": None
        }
