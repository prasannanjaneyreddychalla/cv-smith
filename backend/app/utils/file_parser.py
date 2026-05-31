"""File parsing utilities for profile documents"""

import mimetypes
from pathlib import Path
from typing import Tuple, Optional
import PyPDF2

from .validation import validate_file_format, validate_file_size, sanitize_filename


MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB


def parse_file(file_path: str, file_content: bytes, filename: str) -> Tuple[str, Optional[str]]:
    """
    Parse a user profile file and extract text content.
    
    Args:
        file_path: Path to the file (for MIME type detection)
        file_content: Raw file content as bytes
        filename: Original filename
    
    Returns:
        Tuple of (extracted_text, error_message)
        If successful, error_message is None
        If failed, extracted_text is empty and error_message describes the error
    """
    # Sanitize filename to prevent path traversal
    safe_filename = sanitize_filename(filename)
    
    # Validate file format FIRST (Requirement 2.4)
    is_valid_format, format_error = validate_file_format(safe_filename)
    if not is_valid_format:
        return "", format_error
    
    # Validate file size SECOND (Requirement 2.3)
    is_valid_size, size_error = validate_file_size(len(file_content), safe_filename)
    if not is_valid_size:
        return "", size_error
    
    # Detect file type
    mime_type, _ = mimetypes.guess_type(safe_filename)
    extension = Path(safe_filename).suffix.lower()
    
    # Determine format and parse
    if extension == ".pdf" or (mime_type and "pdf" in mime_type):
        return parse_pdf(file_content, safe_filename)
    elif extension == ".md" or extension == ".markdown":
        return parse_markdown(file_content, safe_filename)
    elif extension == ".txt" or (mime_type and "text" in mime_type):
        return parse_text(file_content, safe_filename)
    else:
        # This should not happen due to format validation above
        supported = ".txt, .md, .pdf"
        return "", f"File {safe_filename} format not supported. Supported formats: {supported}"


def parse_pdf(content: bytes, filename: str) -> Tuple[str, Optional[str]]:
    """Parse PDF file and extract text"""
    try:
        import io
        pdf_file = io.BytesIO(content)
        pdf_reader = PyPDF2.PdfReader(pdf_file)
        
        text_parts = []
        for page in pdf_reader.pages:
            text = page.extract_text()
            if text:
                text_parts.append(text)
        
        if not text_parts:
            return "", f"Could not extract text from PDF {filename}. The file may be image-based or corrupted."
        
        return "\n\n".join(text_parts), None
        
    except Exception as e:
        return "", f"Failed to parse PDF {filename}: {str(e)}"


def parse_markdown(content: bytes, filename: str) -> Tuple[str, Optional[str]]:
    """Parse Markdown file - preserve structure"""
    try:
        text = content.decode('utf-8')
        return text, None
    except UnicodeDecodeError:
        try:
            text = content.decode('latin-1')
            return text, None
        except Exception as e:
            return "", f"Failed to parse Markdown {filename}: {str(e)}"


def parse_text(content: bytes, filename: str) -> Tuple[str, Optional[str]]:
    """Parse plain text file"""
    try:
        text = content.decode('utf-8')
        return text, None
    except UnicodeDecodeError:
        try:
            text = content.decode('latin-1')
            return text, None
        except Exception as e:
            return "", f"Failed to parse text file {filename}: {str(e)}"


def detect_sections(text: str) -> list[str]:
    """
    Detect common CV sections in text.
    
    Args:
        text: Combined text from profile files
    
    Returns:
        List of detected section names
    """
    text_lower = text.lower()
    sections = []
    
    section_keywords = {
        "Work Experience": ["work experience", "professional experience", "employment history", "career history"],
        "Education": ["education", "academic background", "degrees"],
        "Skills": ["skills", "technical skills", "competencies", "expertise"],
        "Projects": ["projects", "portfolio"],
        "Certifications": ["certifications", "certificates", "licenses"],
        "Publications": ["publications", "papers", "research"],
        "Awards": ["awards", "honors", "achievements"]
    }
    
    for section_name, keywords in section_keywords.items():
        if any(keyword in text_lower for keyword in keywords):
            sections.append(section_name)
    
    return sections if sections else ["Profile Content"]
