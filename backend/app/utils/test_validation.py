"""Unit tests for validation utilities"""

import pytest
from .validation import (
    validate_job_url,
    validate_file_format,
    validate_file_size,
    sanitize_text_input,
    sanitize_filename,
    validate_chat_message,
    validate_config_key,
    validate_provider_name,
    validate_model_name,
    MAX_FILE_SIZE,
    MAX_URL_LENGTH,
    MAX_MESSAGE_LENGTH
)


class TestValidateJobUrl:
    """Test job URL validation"""
    
    def test_valid_https_url(self):
        """Valid HTTPS URL should pass"""
        is_valid, error = validate_job_url("https://example.com/jobs/123")
        assert is_valid is True
        assert error is None
    
    def test_valid_http_url(self):
        """Valid HTTP URL should pass"""
        is_valid, error = validate_job_url("http://example.com/jobs/123")
        assert is_valid is True
        assert error is None
    
    def test_missing_protocol(self):
        """URL without protocol should fail"""
        is_valid, error = validate_job_url("example.com/jobs/123")
        assert is_valid is False
        assert "protocol" in error.lower()
    
    def test_invalid_protocol(self):
        """URL with non-HTTP(S) protocol should fail"""
        is_valid, error = validate_job_url("ftp://example.com/jobs/123")
        assert is_valid is False
        assert "http or https" in error.lower()
    
    def test_localhost_rejected(self):
        """Localhost URLs should be rejected for security"""
        is_valid, error = validate_job_url("http://localhost:8000/jobs")
        assert is_valid is False
        assert "local" in error.lower()
    
    def test_private_ip_rejected(self):
        """Private IP addresses should be rejected"""
        test_cases = [
            "http://192.168.1.1/jobs",
            "http://10.0.0.1/jobs",
            "http://172.16.0.1/jobs"
        ]
        for url in test_cases:
            is_valid, error = validate_job_url(url)
            assert is_valid is False
            assert "private" in error.lower()
    
    def test_empty_url(self):
        """Empty URL should fail"""
        is_valid, error = validate_job_url("")
        assert is_valid is False
        assert "required" in error.lower()
    
    def test_none_url(self):
        """None URL should fail"""
        is_valid, error = validate_job_url(None)
        assert is_valid is False
        assert "required" in error.lower()
    
    def test_url_too_long(self):
        """URL exceeding max length should fail"""
        long_url = "https://example.com/" + "a" * MAX_URL_LENGTH
        is_valid, error = validate_job_url(long_url)
        assert is_valid is False
        assert "maximum length" in error.lower()
    
    def test_url_with_suspicious_patterns(self):
        """URL with suspicious patterns should fail"""
        is_valid, error = validate_job_url("https://example.com/../../../etc/passwd")
        assert is_valid is False
        assert "suspicious" in error.lower()
    
    def test_url_without_domain(self):
        """URL without domain should fail"""
        is_valid, error = validate_job_url("https://")
        assert is_valid is False
        assert "domain" in error.lower()


class TestValidateFileFormat:
    """Test file format validation"""
    
    def test_valid_txt_file(self):
        """Valid .txt file should pass"""
        is_valid, error = validate_file_format("resume.txt")
        assert is_valid is True
        assert error is None
    
    def test_valid_md_file(self):
        """Valid .md file should pass"""
        is_valid, error = validate_file_format("profile.md")
        assert is_valid is True
        assert error is None
    
    def test_valid_markdown_file(self):
        """Valid .markdown file should pass"""
        is_valid, error = validate_file_format("profile.markdown")
        assert is_valid is True
        assert error is None
    
    def test_valid_pdf_file(self):
        """Valid .pdf file should pass"""
        is_valid, error = validate_file_format("resume.pdf")
        assert is_valid is True
        assert error is None
    
    def test_case_insensitive(self):
        """File extension check should be case-insensitive"""
        is_valid, error = validate_file_format("RESUME.PDF")
        assert is_valid is True
        assert error is None
    
    def test_invalid_format(self):
        """Invalid file format should fail"""
        is_valid, error = validate_file_format("document.docx")
        assert is_valid is False
        assert "not supported" in error.lower()
        assert ".txt" in error
        assert ".md" in error
        assert ".pdf" in error
    
    def test_empty_filename(self):
        """Empty filename should fail"""
        is_valid, error = validate_file_format("")
        assert is_valid is False
        assert "required" in error.lower()
    
    def test_none_filename(self):
        """None filename should fail"""
        is_valid, error = validate_file_format(None)
        assert is_valid is False
        assert "required" in error.lower()
    
    def test_filename_too_long(self):
        """Filename exceeding max length should fail"""
        long_name = "a" * 300 + ".txt"
        is_valid, error = validate_file_format(long_name)
        assert is_valid is False
        assert "maximum length" in error.lower()


class TestValidateFileSize:
    """Test file size validation"""
    
    def test_valid_small_file(self):
        """Small file should pass"""
        is_valid, error = validate_file_size(1024, "test.txt")  # 1 KB
        assert is_valid is True
        assert error is None
    
    def test_valid_max_size_file(self):
        """File at exactly max size should pass"""
        is_valid, error = validate_file_size(MAX_FILE_SIZE, "test.txt")
        assert is_valid is True
        assert error is None
    
    def test_file_exceeds_limit(self):
        """File exceeding 10 MB should fail"""
        is_valid, error = validate_file_size(MAX_FILE_SIZE + 1, "large.pdf")
        assert is_valid is False
        assert "exceeds 10 mb" in error.lower()
        assert "large.pdf" in error
    
    def test_error_message_shows_actual_size(self):
        """Error message should show actual file size"""
        size = 15 * 1024 * 1024  # 15 MB
        is_valid, error = validate_file_size(size, "huge.pdf")
        assert is_valid is False
        assert "15.0 mb" in error.lower()


class TestSanitizeTextInput:
    """Test text input sanitization"""
    
    def test_normal_text(self):
        """Normal text should pass through"""
        result = sanitize_text_input("Hello, world!")
        assert result == "Hello, world!"
    
    def test_strips_whitespace(self):
        """Leading/trailing whitespace should be stripped"""
        result = sanitize_text_input("  Hello  ")
        assert result == "Hello"
    
    def test_html_escaping(self):
        """HTML characters should be escaped"""
        result = sanitize_text_input("<script>alert('xss')</script>")
        assert "<script>" not in result
        assert "&lt;script&gt;" in result
    
    def test_removes_null_bytes(self):
        """Null bytes should be removed"""
        result = sanitize_text_input("Hello\x00World")
        assert "\x00" not in result
        assert result == "HelloWorld"
    
    def test_normalizes_line_endings(self):
        """Line endings should be normalized"""
        result = sanitize_text_input("Line1\r\nLine2\rLine3\nLine4")
        assert "\r\n" not in result
        assert "\r" not in result
        assert result == "Line1\nLine2\nLine3\nLine4"
    
    def test_truncates_to_max_length(self):
        """Text should be truncated to max length"""
        long_text = "a" * 1000
        result = sanitize_text_input(long_text, max_length=100)
        assert len(result) == 100
    
    def test_empty_string(self):
        """Empty string should return empty"""
        result = sanitize_text_input("")
        assert result == ""
    
    def test_none_input(self):
        """None input should return empty string"""
        result = sanitize_text_input(None)
        assert result == ""


class TestSanitizeFilename:
    """Test filename sanitization"""
    
    def test_normal_filename(self):
        """Normal filename should pass through"""
        result = sanitize_filename("resume.pdf")
        assert result == "resume.pdf"
    
    def test_removes_path_components(self):
        """Path components should be removed"""
        result = sanitize_filename("/etc/passwd")
        assert result == "passwd"
        
        result = sanitize_filename("../../etc/passwd")
        assert result == "passwd"
        
        result = sanitize_filename("C:\\Windows\\System32\\config")
        assert result == "config"
    
    def test_removes_dangerous_characters(self):
        """Dangerous characters should be replaced"""
        result = sanitize_filename("file<>:\"|?*.txt")
        assert "<" not in result
        assert ">" not in result
        assert ":" not in result
        assert '"' not in result
        assert "|" not in result
        assert "?" not in result
        assert "*" not in result
    
    def test_removes_null_bytes(self):
        """Null bytes should be removed"""
        result = sanitize_filename("file\x00name.txt")
        assert "\x00" not in result
    
    def test_strips_leading_trailing_dots(self):
        """Leading/trailing dots should be stripped"""
        result = sanitize_filename("...file.txt...")
        assert not result.startswith(".")
        assert not result.endswith(".")
    
    def test_empty_filename_fallback(self):
        """Empty filename should return fallback"""
        result = sanitize_filename("")
        assert result == "unnamed_file"
        
        result = sanitize_filename("...")
        assert result == "unnamed_file"
    
    def test_none_filename_fallback(self):
        """None filename should return fallback"""
        result = sanitize_filename(None)
        assert result == "unnamed_file"
    
    def test_truncates_long_filename(self):
        """Long filename should be truncated"""
        long_name = "a" * 300 + ".txt"
        result = sanitize_filename(long_name)
        assert len(result) <= 255
        assert result.endswith(".txt")


class TestValidateChatMessage:
    """Test chat message validation"""
    
    def test_valid_message(self):
        """Valid message should pass"""
        is_valid, error = validate_chat_message("Can you add more details?")
        assert is_valid is True
        assert error is None
    
    def test_empty_message(self):
        """Empty message should fail"""
        is_valid, error = validate_chat_message("")
        assert is_valid is False
        assert "empty" in error.lower()
    
    def test_whitespace_only_message(self):
        """Whitespace-only message should fail"""
        is_valid, error = validate_chat_message("   ")
        assert is_valid is False
        assert "empty" in error.lower()
    
    def test_none_message(self):
        """None message should fail"""
        is_valid, error = validate_chat_message(None)
        assert is_valid is False
        assert "required" in error.lower()
    
    def test_message_too_long(self):
        """Message exceeding max length should fail"""
        long_message = "a" * (MAX_MESSAGE_LENGTH + 1)
        is_valid, error = validate_chat_message(long_message)
        assert is_valid is False
        assert "maximum length" in error.lower()


class TestValidateConfigKey:
    """Test configuration key validation"""
    
    def test_valid_config_keys(self):
        """Valid config keys should pass"""
        valid_keys = [
            'openai_api_key',
            'anthropic_api_key',
            'github_token',
            'github_repo_url',
            'langchain_api_key'
        ]
        for key in valid_keys:
            is_valid, error = validate_config_key(key)
            assert is_valid is True, f"Key {key} should be valid"
            assert error is None
    
    def test_invalid_config_key(self):
        """Invalid config key should fail"""
        is_valid, error = validate_config_key("malicious_key")
        assert is_valid is False
        assert "unknown" in error.lower()
    
    def test_empty_key(self):
        """Empty key should fail"""
        is_valid, error = validate_config_key("")
        assert is_valid is False
        assert "required" in error.lower()
    
    def test_none_key(self):
        """None key should fail"""
        is_valid, error = validate_config_key(None)
        assert is_valid is False
        assert "required" in error.lower()
    
    def test_key_with_special_characters(self):
        """Key with special characters should fail"""
        is_valid, error = validate_config_key("key-with-dashes")
        assert is_valid is False
        assert "invalid" in error.lower()


class TestValidateProviderName:
    """Test AI provider name validation"""
    
    def test_valid_providers(self):
        """Valid provider names should pass"""
        valid_providers = ['openai', 'anthropic', 'ollama', 'custom']
        for provider in valid_providers:
            is_valid, error = validate_provider_name(provider)
            assert is_valid is True, f"Provider {provider} should be valid"
            assert error is None
    
    def test_case_insensitive(self):
        """Provider validation should be case-insensitive"""
        is_valid, error = validate_provider_name("OpenAI")
        assert is_valid is True
        assert error is None
    
    def test_invalid_provider(self):
        """Invalid provider should fail"""
        is_valid, error = validate_provider_name("unknown_provider")
        assert is_valid is False
        assert "invalid provider" in error.lower()
    
    def test_empty_provider(self):
        """Empty provider should fail"""
        is_valid, error = validate_provider_name("")
        assert is_valid is False
        assert "required" in error.lower()
    
    def test_none_provider(self):
        """None provider should fail"""
        is_valid, error = validate_provider_name(None)
        assert is_valid is False
        assert "required" in error.lower()


class TestValidateModelName:
    """Test model name validation"""
    
    def test_valid_model_names(self):
        """Valid model names should pass"""
        valid_models = [
            'gpt-4o',
            'gpt-4o-mini',
            'claude-3.5-sonnet',
            'llama2',
            'mistral_7b'
        ]
        for model in valid_models:
            is_valid, error = validate_model_name(model)
            assert is_valid is True, f"Model {model} should be valid"
            assert error is None
    
    def test_empty_model_name(self):
        """Empty model name should fail"""
        is_valid, error = validate_model_name("")
        assert is_valid is False
        assert "empty" in error.lower()
    
    def test_whitespace_only_model_name(self):
        """Whitespace-only model name should fail"""
        is_valid, error = validate_model_name("   ")
        assert is_valid is False
        assert "empty" in error.lower()
    
    def test_none_model_name(self):
        """None model name should fail"""
        is_valid, error = validate_model_name(None)
        assert is_valid is False
        assert "required" in error.lower()
    
    def test_model_name_too_long(self):
        """Model name exceeding max length should fail"""
        long_name = "a" * 101
        is_valid, error = validate_model_name(long_name)
        assert is_valid is False
        assert "too long" in error.lower()
    
    def test_model_name_with_invalid_characters(self):
        """Model name with invalid characters should fail"""
        is_valid, error = validate_model_name("model@name!")
        assert is_valid is False
        assert "invalid characters" in error.lower()
