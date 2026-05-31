# Backend Input Validation and Security

This document describes the input validation and sanitization implementation for the AI CV Builder backend.

## Overview

The backend implements comprehensive input validation and sanitization to prevent security vulnerabilities including:
- **Injection attacks** (SQL, command, XSS)
- **Path traversal attacks**
- **SSRF (Server-Side Request Forgery)**
- **Malicious file uploads**
- **Resource exhaustion**

## Implementation

### Validation Module

Location: `backend/app/utils/validation.py`

This module provides validation and sanitization functions for all user inputs.

### Key Functions

#### URL Validation

```python
validate_job_url(url: str) -> Tuple[bool, Optional[str]]
```

**Purpose**: Validate job listing URLs (Requirement 1.4)

**Security Checks**:
- ✓ Protocol must be HTTP or HTTPS only
- ✓ Rejects localhost and private IP addresses (prevents SSRF)
- ✓ Validates URL structure and domain presence
- ✓ Checks for path traversal patterns (`..`)
- ✓ Enforces maximum URL length (2048 characters)

**Examples**:
```python
# Valid
validate_job_url("https://example.com/jobs/123")  # (True, None)

# Invalid
validate_job_url("ftp://example.com")  # (False, "URL must use HTTP or HTTPS...")
validate_job_url("http://localhost:8000")  # (False, "Local URLs are not allowed...")
validate_job_url("http://192.168.1.1")  # (False, "Private network URLs...")
```

#### File Format Validation

```python
validate_file_format(filename: str) -> Tuple[bool, Optional[str]]
```

**Purpose**: Validate file format BEFORE size check (Requirement 2.4)

**Security Checks**:
- ✓ Only allows `.txt`, `.md`, `.markdown`, `.pdf` extensions
- ✓ Case-insensitive extension matching
- ✓ Enforces maximum filename length (255 characters)

**Examples**:
```python
# Valid
validate_file_format("resume.pdf")  # (True, None)
validate_file_format("profile.MD")  # (True, None)

# Invalid
validate_file_format("document.docx")  # (False, "File format not supported...")
validate_file_format("script.exe")  # (False, "File format not supported...")
```

#### File Size Validation

```python
validate_file_size(file_size: int, filename: str) -> Tuple[bool, Optional[str]]
```

**Purpose**: Validate file size AFTER format check (Requirement 2.3)

**Security Checks**:
- ✓ Enforces 10 MB maximum file size
- ✓ Provides descriptive error with actual file size

**Examples**:
```python
# Valid
validate_file_size(1024, "small.txt")  # (True, None)
validate_file_size(10 * 1024 * 1024, "max.txt")  # (True, None)

# Invalid
validate_file_size(15 * 1024 * 1024, "large.pdf")  # (False, "File large.pdf exceeds 10 MB...")
```

#### Text Input Sanitization

```python
sanitize_text_input(text: str, max_length: Optional[int] = None) -> str
```

**Purpose**: Sanitize all text inputs to prevent injection attacks

**Security Measures**:
- ✓ HTML escaping (prevents XSS)
- ✓ Removes null bytes
- ✓ Normalizes line endings
- ✓ Strips leading/trailing whitespace
- ✓ Optional length truncation

**Examples**:
```python
sanitize_text_input("<script>alert('xss')</script>")
# Returns: "&lt;script&gt;alert('xss')&lt;/script&gt;"

sanitize_text_input("Hello\x00World")
# Returns: "HelloWorld"

sanitize_text_input("  text  ")
# Returns: "text"
```

#### Filename Sanitization

```python
sanitize_filename(filename: str) -> str
```

**Purpose**: Sanitize filenames to prevent path traversal attacks

**Security Measures**:
- ✓ Removes all path components (keeps basename only)
- ✓ Removes dangerous characters
- ✓ Removes null bytes
- ✓ Strips leading/trailing dots and spaces
- ✓ Truncates to 255 characters
- ✓ Returns fallback for empty/invalid names

**Examples**:
```python
sanitize_filename("/etc/passwd")
# Returns: "passwd"

sanitize_filename("../../secret.txt")
# Returns: "secret.txt"

sanitize_filename("file<>:\"|?*.txt")
# Returns: "file_______.txt"

sanitize_filename("")
# Returns: "unnamed_file"
```

#### Chat Message Validation

```python
validate_chat_message(message: str) -> Tuple[bool, Optional[str]]
```

**Purpose**: Validate chat messages

**Security Checks**:
- ✓ Ensures message is not empty
- ✓ Enforces maximum length (10,000 characters)

#### Provider and Model Validation

```python
validate_provider_name(provider: str) -> Tuple[bool, Optional[str]]
validate_model_name(model_name: str) -> Tuple[bool, Optional[str]]
```

**Purpose**: Validate AI provider and model names

**Security Checks**:
- ✓ Whitelist of allowed providers (openai, anthropic, ollama, custom)
- ✓ Model name format validation (alphanumeric, dots, hyphens, underscores only)
- ✓ Maximum length enforcement

#### Configuration Key Validation

```python
validate_config_key(key: str) -> Tuple[bool, Optional[str]]
```

**Purpose**: Validate configuration keys to prevent injection

**Security Checks**:
- ✓ Whitelist of allowed configuration keys
- ✓ Alphanumeric and underscore only
- ✓ Prevents arbitrary key injection

## Integration with Endpoints

### Job Scraping Endpoint

**Endpoint**: `POST /api/scrape`

**Validation Applied**:
1. Sanitize URL input
2. Validate URL format and security
3. Reject if validation fails

**Code**:
```python
job_url = sanitize_text_input(request.job_url, max_length=2048)
is_valid, error_msg = validate_job_url(job_url)
if not is_valid:
    raise HTTPException(status_code=400, detail=error_msg)
```

### Profile Upload Endpoint

**Endpoint**: `POST /api/profile/upload`

**Validation Applied**:
1. Sanitize all filenames
2. Validate file format (FIRST - per Requirement 2.4)
3. Validate file size (SECOND - per Requirement 2.3)
4. Reject if validation fails

**Code**:
```python
safe_filename = sanitize_filename(file.filename or "unnamed_file")
# Validation happens in file_parser.parse_file()
```

**File Parser Integration**:
```python
# In app/utils/file_parser.py
def parse_file(file_path: str, file_content: bytes, filename: str):
    safe_filename = sanitize_filename(filename)
    
    # Format validation FIRST (Requirement 2.4)
    is_valid_format, format_error = validate_file_format(safe_filename)
    if not is_valid_format:
        return "", format_error
    
    # Size validation SECOND (Requirement 2.3)
    is_valid_size, size_error = validate_file_size(len(file_content), safe_filename)
    if not is_valid_size:
        return "", size_error
    
    # Continue with parsing...
```

### CV Generation Endpoint

**Endpoint**: `POST /api/generate`

**Validation Applied**:
1. Validate provider name
2. Validate model name
3. Sanitize API key and base URL
4. Reject if validation fails

### Chat Refinement Endpoint

**Endpoint**: `POST /api/chat`

**Validation Applied**:
1. Validate chat message
2. Sanitize message content
3. Validate provider and model
4. Sanitize API credentials

### Configuration Update Endpoint

**Endpoint**: `POST /api/config`

**Validation Applied**:
1. Validate configuration key (whitelist)
2. Sanitize configuration value
3. Reject if validation fails

## Security Best Practices

### Defense in Depth

The implementation uses multiple layers of security:

1. **Input Validation**: Reject invalid inputs at the API boundary
2. **Sanitization**: Clean inputs that pass validation
3. **Whitelisting**: Only allow known-good values where possible
4. **Length Limits**: Prevent resource exhaustion
5. **Type Checking**: Ensure inputs are expected types

### OWASP Top 10 Coverage

| Vulnerability | Mitigation |
|--------------|------------|
| **A03:2021 – Injection** | HTML escaping, null byte removal, input sanitization |
| **A01:2021 – Broken Access Control** | Path traversal prevention in filenames |
| **A10:2021 – SSRF** | URL validation, localhost/private IP blocking |
| **A04:2021 – Insecure Design** | Whitelist validation for providers and config keys |
| **A05:2021 – Security Misconfiguration** | Strict file format and size limits |

## Testing

### Unit Tests

Location: `backend/app/utils/test_validation.py`

Comprehensive test suite covering:
- ✓ Valid inputs (positive tests)
- ✓ Invalid inputs (negative tests)
- ✓ Edge cases (empty, null, max length)
- ✓ Security scenarios (injection, traversal, SSRF)

### Manual Test Script

Location: `backend/test_validation_manual.py`

Quick validation test script that can be run without pytest:
```bash
python3 test_validation_manual.py
```

## Constants

```python
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10 MB
MAX_URL_LENGTH = 2048
MAX_MESSAGE_LENGTH = 10000
MAX_FILENAME_LENGTH = 255
ALLOWED_FILE_EXTENSIONS = {'.txt', '.md', '.markdown', '.pdf'}
ALLOWED_URL_SCHEMES = {'http', 'https'}
```

## Requirements Mapping

| Requirement | Implementation |
|------------|----------------|
| **1.4** | `validate_job_url()` - HTTP/HTTPS only, no localhost/private IPs |
| **2.3** | `validate_file_size()` - 10 MB limit with descriptive error |
| **2.4** | `validate_file_format()` - Format check BEFORE size check |

## Future Enhancements

Potential improvements for future iterations:

1. **Rate Limiting**: Add request rate limiting per IP/user
2. **Content Scanning**: Integrate virus/malware scanning for uploaded files
3. **Advanced URL Validation**: Check against known malicious domains
4. **Audit Logging**: Log all validation failures for security monitoring
5. **CAPTCHA**: Add CAPTCHA for public-facing endpoints
6. **File Content Validation**: Verify PDF/text file structure integrity

## Maintenance

When adding new endpoints or inputs:

1. ✓ Add validation function to `validation.py`
2. ✓ Add unit tests to `test_validation.py`
3. ✓ Apply validation in endpoint handler
4. ✓ Update this documentation
5. ✓ Test with malicious inputs

## References

- [OWASP Input Validation Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Input_Validation_Cheat_Sheet.html)
- [OWASP SSRF Prevention](https://cheatsheetseries.owasp.org/cheatsheets/Server_Side_Request_Forgery_Prevention_Cheat_Sheet.html)
- [CWE-22: Path Traversal](https://cwe.mitre.org/data/definitions/22.html)
- [CWE-79: Cross-site Scripting](https://cwe.mitre.org/data/definitions/79.html)
