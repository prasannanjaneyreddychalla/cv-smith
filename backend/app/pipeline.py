"""LangChain pipeline orchestration"""

from typing import Dict, Any, Optional
from langchain_core.language_models import BaseChatModel

from .chains.scraper import JobScraperChain
from .chains.parser import ProfileParserChain
from .chains.generator import CVGeneratorChain
from .chains.github import GitHubPushChain
from .chains.chat import ChatRefinementChain
from .session import session_manager
from .models import LaTeXCV


class CVBuilderPipeline:
    """Main LangChain pipeline orchestrator for CV generation workflow"""
    
    def __init__(self, llm: Optional[BaseChatModel] = None):
        """
        Initialize pipeline with all chains.
        
        Args:
            llm: Language model for CV generation and chat (optional, required for generate/chat operations)
        """
        self.llm = llm
        
        # Initialize chains that don't need LLM
        self.scraper_chain = JobScraperChain()
        self.parser_chain = ProfileParserChain()
        self.github_chain = GitHubPushChain()
        
        # Initialize LLM-dependent chains only if LLM is provided
        self._generator_chain = None
        self._chat_chain = None
    
    @property
    def generator_chain(self):
        """Lazy initialization of generator chain"""
        if self._generator_chain is None:
            if self.llm is None:
                raise ValueError("LLM is required for CV generation. Please configure an AI provider.")
            self._generator_chain = CVGeneratorChain(self.llm)
        return self._generator_chain
    
    @property
    def chat_chain(self):
        """Lazy initialization of chat chain"""
        if self._chat_chain is None:
            if self.llm is None:
                raise ValueError("LLM is required for chat refinement. Please configure an AI provider.")
            self._chat_chain = ChatRefinementChain(self.llm)
        return self._chat_chain
    
    async def scrape_job(self, job_url: str) -> Dict[str, Any]:
        """
        Step 1: Scrape job listing.
        
        Args:
            job_url: URL of job listing
        
        Returns:
            Result dictionary with job_description or error
        """
        result = await self.scraper_chain.ainvoke({"job_url": job_url})
        
        if result.get("error"):
            return result
        
        # Save to session
        job_desc = result.get("job_description")
        if job_desc:
            session_manager.save_job_description(job_desc)
        
        return result
    
    def parse_profile(self, profile_files: list) -> Dict[str, Any]:
        """
        Step 2: Parse user profile files.
        
        Args:
            profile_files: List of file data dictionaries
        
        Returns:
            Result dictionary with user_profile or error
        """
        result = self.parser_chain.invoke({"profile_files": profile_files})
        
        if result.get("error"):
            return result
        
        # Save to session
        user_profile = result.get("user_profile")
        if user_profile:
            session_manager.save_user_profile(user_profile)
        
        return result
    
    async def generate_cv(
        self,
        job_description: Any = None,
        user_profile: Any = None
    ) -> Dict[str, Any]:
        """
        Step 3: Generate LaTeX CV.
        
        Args:
            job_description: Job description (optional, uses session if not provided)
            user_profile: User profile (optional, uses session if not provided)
        
        Returns:
            Result dictionary with latex_cv or error
        """
        # Get from session if not provided
        session = session_manager.get_session()
        
        if not job_description:
            job_description = session.job_description
        if not user_profile:
            user_profile = session.user_profile
        
        if not job_description or not user_profile:
            return {"error": "Missing job description or user profile"}
        
        # Prepare input
        input_data = {
            "job_description": job_description,
            "user_profile": user_profile,
            "job_title": job_description.title if hasattr(job_description, 'title') else "Position",
            "company": job_description.company if hasattr(job_description, 'company') else "Company"
        }
        
        result = await self.generator_chain.ainvoke(input_data)
        
        if result.get("error"):
            return result
        
        # Save to session
        latex_cv = result.get("latex_cv")
        if latex_cv:
            session_manager.save_latex_cv(latex_cv, save_permanent_copy=True)
        
        return result
    
    def push_to_github(self, latex_cv: Any = None) -> Dict[str, Any]:
        """
        Step 4: Push CV to GitHub.
        
        Args:
            latex_cv: LaTeX CV (optional, uses session if not provided)
        
        Returns:
            Result dictionary with push_success or error
        """
        # Get from session if not provided
        if not latex_cv:
            session = session_manager.get_session()
            latex_cv = session.latex_cv
        
        if not latex_cv:
            return {"error": "No LaTeX CV available"}
        
        # Prepare input
        input_data = {
            "latex_cv": latex_cv,
            "job_title": latex_cv.job_title if hasattr(latex_cv, 'job_title') else "Position",
            "company": latex_cv.company if hasattr(latex_cv, 'company') else "Company"
        }
        
        result = self.github_chain.invoke(input_data)
        return result
    
    async def refine_cv(self, message: str, latex_cv: Any = None) -> Dict[str, Any]:
        """
        Step 5: Refine CV through chat.
        
        Args:
            message: User's refinement request
            latex_cv: LaTeX CV (optional, uses session if not provided)
        
        Returns:
            Result dictionary with chat_response and proposed_changes
        """
        # Get from session if not provided
        if not latex_cv:
            session = session_manager.get_session()
            latex_cv = session.latex_cv
        
        if not latex_cv:
            return {"error": "No LaTeX CV available"}
        
        # Prepare input
        input_data = {
            "message": message,
            "latex_cv": latex_cv
        }
        
        result = await self.chat_chain.ainvoke(input_data)
        return result
    
    def accept_changes(self, new_latex_content: str) -> Dict[str, Any]:
        """
        Accept chat-proposed changes and update CV.
        
        Args:
            new_latex_content: New LaTeX content from chat
        
        Returns:
            Result dictionary with updated latex_cv
        """
        session = session_manager.get_session()
        current_cv = session.latex_cv
        
        if not current_cv:
            return {"error": "No current CV to update"}
        
        # Create updated CV
        updated_cv = LaTeXCV(
            content=new_latex_content,
            filename=current_cv.filename,
            job_title=current_cv.job_title,
            company=current_cv.company,
            version=current_cv.version + 1
        )
        
        # Save to session
        session_manager.save_latex_cv(updated_cv, save_permanent_copy=False)
        
        return {
            "latex_cv": updated_cv,
            "success": True
        }
    
    async def auto_push_after_refinement(self) -> Dict[str, Any]:
        """
        Automatically push CV to GitHub after accepting chat changes.
        
        Returns:
            Result dictionary with push_success or error
        """
        return self.push_to_github()
    
    def reset_chat_history(self):
        """Clear chat history for new refinement session"""
        self.chat_chain.clear_history()
        session_manager.clear_chat_history()
