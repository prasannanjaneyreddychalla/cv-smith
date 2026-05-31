"""Web scraping utilities using Playwright"""

import platform
from pathlib import Path
from typing import Optional, Tuple
from playwright.async_api import async_playwright, TimeoutError as PlaywrightTimeout

from .validation import validate_job_url


def get_chrome_profile_path() -> Optional[str]:
    """
    Detect Chrome profile path for the current operating system.
    
    Returns:
        Path to Chrome user data directory, or None if not found
    """
    system = platform.system()
    
    if system == "Linux":
        path = Path.home() / ".config" / "google-chrome" / "Default"
    elif system == "Darwin":  # macOS
        path = Path.home() / "Library" / "Application Support" / "Google" / "Chrome" / "Default"
    elif system == "Windows":
        path = Path.home() / "AppData" / "Local" / "Google" / "Chrome" / "User Data" / "Default"
    else:
        return None
    
    return str(path.parent) if path.parent.exists() else None


async def scrape_job_listing(url: str, timeout: int = 30000) -> Tuple[str, Optional[str]]:
    """
    Scrape job listing content from a URL using Playwright with Chrome profile.
    
    Args:
        url: Job listing URL to scrape
        timeout: Page load timeout in milliseconds (default: 30000 = 30 seconds)
    
    Returns:
        Tuple of (extracted_text, error_message)
        If successful, error_message is None
        If failed, extracted_text is empty and error_message describes the error
    
    Raises:
        Exception: For unexpected errors during scraping
    """
    # Validate URL format and security (Requirement 1.4)
    is_valid, error_msg = validate_job_url(url)
    if not is_valid:
        return "", error_msg
    
    chrome_profile = get_chrome_profile_path()
    
    try:
        async with async_playwright() as p:
            # Launch browser with user profile if available
            if chrome_profile:
                browser = await p.chromium.launch_persistent_context(
                    user_data_dir=chrome_profile,
                    headless=True,
                    args=['--disable-blink-features=AutomationControlled']
                )
                page = await browser.new_page()
            else:
                browser = await p.chromium.launch(headless=True)
                page = await browser.new_page()
            
            try:
                # Navigate to URL with timeout
                response = await page.goto(url, timeout=timeout, wait_until="networkidle")
                
                # Check HTTP status
                if response and response.status != 200:
                    await browser.close()
                    return "", f"HTTP {response.status}: Failed to load page"
                
                # Wait for dynamic content to load
                # Try to wait for common job posting elements
                try:
                    # Wait for job description content (common selectors)
                    await page.wait_for_selector('body', timeout=5000)
                    
                    # Additional wait for JavaScript-heavy sites like Workday
                    await page.wait_for_timeout(5000)
                    
                    # Try to wait for specific content indicators
                    # This helps with sites that load content dynamically
                    await page.wait_for_function("""
                        () => {
                            const bodyText = document.body.innerText || '';
                            return bodyText.length > 200;
                        }
                    """, timeout=10000)
                except:
                    # If specific waits fail, just continue with what we have
                    pass
                
                # Extract all visible text
                text_content = await page.evaluate("""
                    () => {
                        // Remove script and style elements
                        const scripts = document.querySelectorAll('script, style, noscript');
                        scripts.forEach(el => el.remove());
                        
                        // Get body text
                        return document.body.innerText || document.body.textContent;
                    }
                """)
                
                await browser.close()
                
                if not text_content or len(text_content.strip()) < 50:
                    return "", "Page loaded but no meaningful content found. The page may require authentication."
                
                return text_content.strip(), None
                
            except PlaywrightTimeout:
                await browser.close()
                return "", f"Page load timeout: Failed to load within {timeout/1000} seconds"
            
    except Exception as e:
        error_msg = str(e)
        if "net::ERR_NAME_NOT_RESOLVED" in error_msg or "NS_ERROR_UNKNOWN_HOST" in error_msg:
            return "", "Cannot resolve domain name. Check the URL and your internet connection."
        elif "net::ERR_CONNECTION_REFUSED" in error_msg:
            return "", "Connection refused. The server may be down or the URL is incorrect."
        else:
            return "", f"Scraping error: {error_msg}"


def extract_job_details(raw_text: str) -> dict:
    """
    Extract structured job details from raw text.
    Uses improved heuristics to capture more content.
    
    Args:
        raw_text: Raw text content from job listing
    
    Returns:
        Dictionary with extracted fields (title, company, responsibilities, etc.)
    """
    lines = [line.strip() for line in raw_text.split('\n') if line.strip()]
    
    # Initialize result with all raw text (most important for CV generation)
    result = {
        "title": "Position",
        "company": "Company",
        "responsibilities": [],
        "required_qualifications": [],
        "preferred_qualifications": [],
        "raw_text": raw_text  # Full content always preserved
    }
    
    if not lines:
        return result
    
    # Try to extract title and company from first few lines
    # Common patterns: Title is often in first 5 lines, company in first 10
    for i, line in enumerate(lines[:10]):
        line_lower = line.lower()
        # Skip navigation/menu items
        if len(line) < 5 or any(skip in line_lower for skip in ['sign in', 'log in', 'menu', 'search', 'apply', 'save job']):
            continue
        # First substantial line is likely the title
        if result["title"] == "Position" and len(line) > 5 and len(line) < 100:
            result["title"] = line
        # Look for company name
        elif 'company' not in line_lower and len(line) > 2 and len(line) < 80:
            if result["company"] == "Company":
                result["company"] = line
    
    # Extract sections with improved keyword matching
    current_section = None
    section_content = []
    
    for line in lines:
        line_lower = line.lower()
        
        # Skip very short lines and navigation elements
        if len(line) < 3:
            continue
            
        # Detect section headers (more comprehensive)
        if any(keyword in line_lower for keyword in [
            "responsibilities", "what you'll do", "what you will do", "role description",
            "duties", "key responsibilities", "your role", "about the role"
        ]):
            # Save previous section
            if current_section and section_content:
                result[current_section].extend(section_content)
            current_section = "responsibilities"
            section_content = []
            continue
            
        elif any(keyword in line_lower for keyword in [
            "required qualifications", "requirements", "must have", "required skills",
            "minimum qualifications", "what we're looking for", "you have", "you bring",
            "basic qualifications", "required experience"
        ]):
            if current_section and section_content:
                result[current_section].extend(section_content)
            current_section = "required_qualifications"
            section_content = []
            continue
            
        elif any(keyword in line_lower for keyword in [
            "preferred qualifications", "nice to have", "bonus", "preferred skills",
            "additional qualifications", "plus", "preferred experience", "ideal candidate"
        ]):
            if current_section and section_content:
                result[current_section].extend(section_content)
            current_section = "preferred_qualifications"
            section_content = []
            continue
        
        # Add content to current section
        if current_section and len(line) > 10:
            # Clean up bullet points and extra whitespace
            clean_line = line.lstrip("•-*→▪◦ ").strip()
            if clean_line and len(clean_line) > 5:
                section_content.append(clean_line)
    
    # Save last section
    if current_section and section_content:
        result[current_section].extend(section_content)
    
    # If we didn't extract much structured data, that's OK - raw_text has everything
    # The CV generator uses raw_text primarily
    
    return result
