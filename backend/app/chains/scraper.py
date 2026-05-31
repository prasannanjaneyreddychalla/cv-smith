"""Job scraper LangChain component"""

from typing import Any, Dict
from langchain_core.runnables import Runnable
from datetime import datetime

from ..utils.scraping import scrape_job_listing, extract_job_details
from ..models import JobDescription


class JobScraperChain(Runnable):
    """LangChain runnable for job scraping"""
    
    def __init__(self):
        pass
    
    async def ainvoke(self, input: Dict[str, Any], config: Any = None) -> Dict[str, Any]:
        """
        Async invoke - scrape job listing from URL.
        
        Args:
            input: Dictionary with 'job_url' key
            config: Optional run configuration
        
        Returns:
            Dictionary with job_description, job_title, company, and original input
        """
        job_url = input.get("job_url")
        if not job_url:
            return {
                **input,
                "error": "No job_url provided"
            }
        
        # Scrape the page
        raw_text, error = await scrape_job_listing(job_url)
        
        if error:
            return {
                **input,
                "error": error
            }
        
        # Extract structured data
        job_data = extract_job_details(raw_text)
        
        # Create JobDescription model
        job_description = JobDescription(
            title=job_data["title"],
            company=job_data["company"],
            responsibilities=job_data["responsibilities"],
            required_qualifications=job_data["required_qualifications"],
            preferred_qualifications=job_data["preferred_qualifications"],
            raw_text=job_data["raw_text"],
            scraped_at=datetime.now()
        )
        
        return {
            **input,
            "job_description": job_description,
            "job_title": job_description.title,
            "company": job_description.company,
            "error": None
        }
    
    def invoke(self, input: Dict[str, Any], config: Any = None) -> Dict[str, Any]:
        """
        Sync invoke - not recommended, use ainvoke instead.
        """
        import asyncio
        return asyncio.run(self.ainvoke(input, config))
