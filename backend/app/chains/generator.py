"""CV generator LangChain component"""

from typing import Any, Dict
from langchain_core.runnables import Runnable
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.language_models import BaseChatModel
from datetime import datetime
from pathlib import Path

from ..models import LaTeXCV


# System prompt for CV generation
CV_GENERATION_SYSTEM_PROMPT = """You are an expert CV writer specializing in ATS-friendly LaTeX CVs.

CRITICAL REQUIREMENTS:
- Write in a natural, human tone (not robotic or keyword-stuffed)
- Use single-column layout ONLY (no tables, graphics, or multi-column layouts)
- Include ONLY standard LaTeX packages (geometry, enumitem, hyperref, inputenc, fontenc)
- Tailor content specifically to the job description provided
- Emphasize relevant experience and skills from the user's profile
- Include quantified achievements wherever the user profile provides measurable data (numbers, percentages, currency)
- Limit output to a maximum of 2 pages
- Omit any sections where the user has not provided content
- Ensure the output is a complete, compilable LaTeX document

OUTPUT FORMAT:
You must generate a complete LaTeX CV document using the template structure provided.
Replace ALL placeholder variables ({{NAME}}, {{EMAIL}}, etc.) with actual content from the user profile.
For sections like Work Experience, Education, Skills - generate the actual LaTeX code with proper formatting.

JOB DESCRIPTION:
{job_description}

USER PROFILE:
{user_profile}

LATEX TEMPLATE STRUCTURE:
{latex_template}

Generate the complete LaTeX CV now. Output ONLY the LaTeX code, no explanations or markdown."""


class CVGeneratorChain(Runnable):
    """LangChain runnable for CV generation"""
    
    def __init__(self, llm: BaseChatModel):
        self._llm = llm
        
        # Load template
        template_path = Path(__file__).parent.parent.parent / "templates" / "cv_template.tex"
        with open(template_path, 'r') as f:
            self._latex_template = f.read()
        
        # Create prompt
        self._prompt = ChatPromptTemplate.from_messages([
            ("system", CV_GENERATION_SYSTEM_PROMPT),
            ("user", "Generate the CV now.")
        ])
        
        # Create chain
        self._chain = self._prompt | self._llm | StrOutputParser()
    
    async def ainvoke(self, input: Dict[str, Any], config: Any = None) -> Dict[str, Any]:
        """
        Async invoke - generate LaTeX CV.
        
        Args:
            input: Dictionary with job_description, user_profile, job_title, company
            config: Optional run configuration
        
        Returns:
            Dictionary with latex_cv, cv_filename, and original input
        """
        job_description = input.get("job_description")
        user_profile = input.get("user_profile")
        job_title = input.get("job_title", "Position")
        company = input.get("company", "Company")
        
        if not job_description or not user_profile:
            return {
                **input,
                "error": "Missing job_description or user_profile"
            }
        
        # Format job description for prompt
        if hasattr(job_description, 'raw_text'):
            job_desc_text = job_description.raw_text
        else:
            job_desc_text = str(job_description)
        
        # Format user profile for prompt
        if hasattr(user_profile, 'raw_content'):
            profile_text = user_profile.raw_content
        else:
            profile_text = str(user_profile)
        
        try:
            # Generate CV
            latex_content = await self._chain.ainvoke({
                "job_description": job_desc_text,
                "user_profile": profile_text,
                "latex_template": self._latex_template
            })
            
            # Clean up output (remove markdown code blocks if present)
            latex_content = latex_content.strip()
            if latex_content.startswith("```latex"):
                latex_content = latex_content[8:]
            if latex_content.startswith("```"):
                latex_content = latex_content[3:]
            if latex_content.endswith("```"):
                latex_content = latex_content[:-3]
            latex_content = latex_content.strip()
            
            # Generate filename
            date_str = datetime.now().strftime("%Y-%m-%d")
            safe_company = self._sanitize_filename(company)
            safe_title = self._sanitize_filename(job_title)
            filename = f"{safe_company}_{safe_title}_{date_str}.tex"
            
            # Create LaTeXCV model
            latex_cv = LaTeXCV(
                content=latex_content,
                filename=filename,
                job_title=job_title,
                company=company,
                generated_at=datetime.now(),
                version=1
            )
            
            return {
                **input,
                "latex_cv": latex_cv,
                "cv_filename": filename,
                "error": None
            }
            
        except Exception as e:
            return {
                **input,
                "error": f"CV generation failed: {str(e)}"
            }
    
    def invoke(self, input: Dict[str, Any], config: Any = None) -> Dict[str, Any]:
        """Sync invoke - use ainvoke instead"""
        import asyncio
        return asyncio.run(self.ainvoke(input, config))
    
    def _sanitize_filename(self, text: str) -> str:
        """Sanitize text for use in filename"""
        text = text.replace(' ', '-')
        allowed_chars = set('abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_')
        text = ''.join(c for c in text if c in allowed_chars)
        return text[:50]  # Limit length
