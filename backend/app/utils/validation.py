"""Input validation and sanitization utilities"""

import re
from typing import Tuple, Optional
from urllib.parse import urlparse
import html


# Constants
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB
ALLOWED_FILE_EXTENSIONS = {'.txt', '.md', '.markdown', '.pdf'}
ALLOWED_URL_SCHEMES = {'http', 'https'}
MAX_URL_LENGTH = 2048
MAX_MESSAGE_LENGTH = 10000
MAX_FILENAME_LENGTH = 255


def validate_job_url(url: str) -> Tuple[bool, Optional[str]]:
    """
    Validate job URL format and security.
    
    Args:
        url: Job listing URL to validate
    
    Returns:
        Tuple of (is_valid, error_message)
        If valid, error_message is None
        If invalid, error_message describes the issue
    """
    # Check if URL is provided
    if not url or not isinstance(url, str):
        return False, "URL is required"
    
    # Strip whitespace
    url = url.strip()
    
    # Check length
    if len(url) > MAX_URL_LENGTH:
        return False, f"URL exceeds maximum length of {MAX_URL_LENGTH} characters"
    
    # Parse URL
    try:
        parsed = urlparse(url)
    except Exception:
        return False, "Invalid URL format"
    
    # Validate scheme (HTTP/HTTPS only)
    if not parsed.scheme:
        return False, "URL must include protocol (http:// or https://)"
    
    if parsed.scheme.lower() not in ALLOWED_URL_SCHEMES:
        return False, f"URL must use HTTP or HTTPS protocol only. Got: {parsed.scheme}"
    
    # Validate netloc (domain)
    if not parsed.netloc:
        return False, "URL must include a valid domain name"
    
    # Check for localhost/private IPs (security concern)
    netloc_lower = parsed.netloc.lower()
    if any(pattern in netloc_lower for pattern in ['localhost', '127.0.0.1', '0.0.0.0', '::1']):
        return False, "Local URLs are not allowed for security reasons"
    
    # Check for private IP ranges (basic check)
    if re.match(r'^(10\.|172\.(1[6-9]|2[0-9]|3[01])\.|192\.168\.)', netloc_lower):
        return False, "Private network URLs are not allowed for security reasons"
    
    # Check for suspicious patterns
    if '..' in url or url.count('//') > 1:
        return False, "URL contains suspicious patterns"
    
    return True, None


def validate_file_format(filename: str) -> Tuple[bool, Optional[str]]:
    """
    Validate file format before size check (per Requirement 2.4).
    
    Args:
        filename: Name of the uploaded file
    
    Returns:
        Tuple of (is_valid, error_message)
        If valid, error_message is None
        If invalid, error_message describes the issue
    """
    if not filename or not isinstance(filename, str):
        return False, "Filename is required"
    
    # Check filename length
    if len(filename) > MAX_FILENAME_LENGTH:
        return False, f"Filename exceeds maximum length of {MAX_FILENAME_LENGTH} characters"
    
    # Get file extension
    filename_lower = filename.lower()
    extension = None
    for ext in ALLOWED_FILE_EXTENSIONS:
        if filename_lower.endswith(ext):
            extension = ext
            break
    
    if not extension:
        supported = ", ".join(sorted(ALLOWED_FILE_EXTENSIONS))
        return False, f"File format not supported. Supported formats: {supported}"
    
    return True, None


def validate_file_size(file_size: int, filename: str) -> Tuple[bool, Optional[str]]:
    """
    Validate file size (per Requirement 2.3).
    
    Args:
        file_size: Size of the file in bytes
        filename: Name of the file (for error message)
    
    Returns:
        Tuple of (is_valid, error_message)
        If valid, error_message is None
        If invalid, error_message describes the issue
    """
    if file_size > MAX_FILE_SIZE:
        size_mb = file_size / 1024 / 1024
        return False, f"File {filename} exceeds 10 MB size limit ({size_mb:.1f} MB)"
    
    return True, None


def sanitize_text_input(text: str, max_length: Optional[int] = None) -> str:
    """
    Sanitize text input to prevent injection attacks.
    
    Args:
        text: Input text to sanitize
        max_length: Optional maximum length to truncate to
    
    Returns:
        Sanitized text
    """
    if not text or not isinstance(text, str):
        return ""
    
    # Strip leading/trailing whitespace
    text = text.strip()
    
    # Truncate if needed
    if max_length and len(text) > max_length:
        text = text[:max_length]
    
    # HTML escape to prevent XSS
    text = html.escape(text)
    
    # Remove null bytes
    text = text.replace('\x00', '')
    
    # Normalize line endings
    text = text.replace('\r\n', '\n').replace('\r', '\n')
    
    return text


def sanitize_filename(filename: str) -> str:
    """
    Sanitize filename to prevent path traversal attacks.
    
    Args:
        filename: Original filename
    
    Returns:
        Sanitized filename (basename only, no path components)
    """
    if not filename or not isinstance(filename, str):
        return "unnamed_file"
    
    # Remove any path components
    import os
    filename = os.path.basename(filename)
    
    # Remove null bytes
    filename = filename.replace('\x00', '')
    
    # Remove or replace dangerous characters
    # Keep only alphanumeric, dots, hyphens, underscores
    filename = re.sub(r'[^\w\s\-\.]', '_', filename)
    
    # Remove leading/trailing dots and spaces
    filename = filename.strip('. ')
    
    # Ensure it's not empty
    if not filename:
        return "unnamed_file"
    
    # Truncate if too long
    if len(filename) > MAX_FILENAME_LENGTH:
        name, ext = os.path.splitext(filename)
        max_name_len = MAX_FILENAME_LENGTH - len(ext)
        filename = name[:max_name_len] + ext
    
    return filename


def validate_chat_message(message: str) -> Tuple[bool, Optional[str]]:
    """
    Validate chat message input.
    
    Args:
        message: Chat message to validate
    
    Returns:
        Tuple of (is_valid, error_message)
        If valid, error_message is None
        If invalid, error_message describes the issue
    """
    if not message or not isinstance(message, str):
        return False, "Message is required"
    
    # Strip whitespace
    message = message.strip()
    
    if not message:
        return False, "Message cannot be empty"
    
    if len(message) > MAX_MESSAGE_LENGTH:
        return False, f"Message exceeds maximum length of {MAX_MESSAGE_LENGTH} characters"
    
    return True, None


def validate_config_key(key: str) -> Tuple[bool, Optional[str]]:
    """
    Validate configuration key to prevent injection.
    
    Args:
        key: Configuration key to validate
    
    Returns:
        Tuple of (is_valid, error_message)
        If valid, error_message is None
        If invalid, error_message describes the issue
    """
    if not key or not isinstance(key, str):
        return False, "Configuration key is required"
    
    # Only allow alphanumeric and underscores
    if not re.match(r'^[a-zA-Z_][a-zA-Z0-9_]*$', key):
        return False, "Invalid configuration key format"
    
    # Check against allowed keys
    allowed_keys = {
        'openai_api_key',
        'anthropic_api_key',
        'custom_endpoint_url',
        'custom_endpoint_api_key',
        'custom_model_name',
        'github_token',
        'github_repo_url',
        'github_branch',
        'overleaf_project_url',
        'langchain_tracing_v2',
        'langchain_api_key',
        'langchain_project',
        'langchain_endpoint'
    }
    
    if key not in allowed_keys:
        return False, f"Unknown configuration key: {key}"
    
    return True, None


def validate_provider_name(provider: str) -> Tuple[bool, Optional[str]]:
    """
    Validate AI provider name.
    
    Args:
        provider: Provider name to validate
    
    Returns:
        Tuple of (is_valid, error_message)
        If valid, error_message is None
        If invalid, error_message describes the issue
    """
    if not provider or not isinstance(provider, str):
        return False, "Provider name is required"
    
    allowed_providers = {'openai', 'anthropic', 'ollama', 'custom'}
    
    if provider.lower() not in allowed_providers:
        return False, f"Invalid provider. Allowed: {', '.join(allowed_providers)}"
    
    return True, None


def validate_model_name(model_name: str) -> Tuple[bool, Optional[str]]:
    """
    Validate model name format.
    
    Args:
        model_name: Model name to validate
    
    Returns:
        Tuple of (is_valid, error_message)
        If valid, error_message is None
        If invalid, error_message describes the issue
    """
    if not model_name or not isinstance(model_name, str):
        return False, "Model name is required"
    
    # Strip whitespace
    model_name = model_name.strip()
    
    if not model_name:
        return False, "Model name cannot be empty"
    
    # Check length
    if len(model_name) > 100:
        return False, "Model name is too long"
    
    # Basic format check (alphanumeric, dots, hyphens, underscores)
    if not re.match(r'^[a-zA-Z0-9\.\-_]+$', model_name):
        return False, "Model name contains invalid characters"
    
    return True, None
