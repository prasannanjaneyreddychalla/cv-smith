#!/usr/bin/env python3
"""Manual validation test script"""

import sys
sys.path.insert(0, '.')

from app.utils.validation import (
    validate_job_url,
    validate_file_format,
    validate_file_size,
    sanitize_text_input,
    sanitize_filename,
    validate_chat_message,
    validate_provider_name,
    validate_model_name
)

def test_url_validation():
    """Test URL validation"""
    print("Testing URL validation...")
    
    # Valid URLs
    assert validate_job_url("https://example.com/jobs/123")[0] is True
    assert validate_job_url("http://example.com/jobs")[0] is True
    print("✓ Valid URLs pass")
    
    # Invalid URLs
    assert validate_job_url("ftp://example.com")[0] is False
    assert validate_job_url("http://localhost:8000")[0] is False
    assert validate_job_url("http://192.168.1.1")[0] is False
    assert validate_job_url("example.com")[0] is False
    print("✓ Invalid URLs rejected")
    
    print("✓ URL validation tests passed\n")

def test_file_validation():
    """Test file validation"""
    print("Testing file validation...")
    
    # Valid formats
    assert validate_file_format("resume.pdf")[0] is True
    assert validate_file_format("profile.md")[0] is True
    assert validate_file_format("doc.txt")[0] is True
    print("✓ Valid file formats pass")
    
    # Invalid formats
    assert validate_file_format("doc.docx")[0] is False
    assert validate_file_format("image.jpg")[0] is False
    print("✓ Invalid file formats rejected")
    
    # File size
    assert validate_file_size(1024, "small.txt")[0] is True
    assert validate_file_size(10 * 1024 * 1024, "max.txt")[0] is True
    assert validate_file_size(11 * 1024 * 1024, "large.txt")[0] is False
    print("✓ File size validation works")
    
    print("✓ File validation tests passed\n")

def test_sanitization():
    """Test input sanitization"""
    print("Testing input sanitization...")
    
    # Text sanitization
    assert sanitize_text_input("  Hello  ") == "Hello"
    assert "<script>" not in sanitize_text_input("<script>alert('xss')</script>")
    assert "\x00" not in sanitize_text_input("Hello\x00World")
    print("✓ Text sanitization works")
    
    # Filename sanitization
    assert sanitize_filename("/etc/passwd") == "passwd"
    assert sanitize_filename("../../file.txt") == "file.txt"
    assert sanitize_filename("") == "unnamed_file"
    print("✓ Filename sanitization works")
    
    print("✓ Sanitization tests passed\n")

def test_chat_validation():
    """Test chat message validation"""
    print("Testing chat message validation...")
    
    assert validate_chat_message("Can you help?")[0] is True
    assert validate_chat_message("")[0] is False
    assert validate_chat_message("   ")[0] is False
    assert validate_chat_message("a" * 10001)[0] is False
    print("✓ Chat message validation works")
    
    print("✓ Chat validation tests passed\n")

def test_provider_validation():
    """Test provider and model validation"""
    print("Testing provider/model validation...")
    
    # Valid providers
    assert validate_provider_name("openai")[0] is True
    assert validate_provider_name("anthropic")[0] is True
    assert validate_provider_name("ollama")[0] is True
    assert validate_provider_name("custom")[0] is True
    print("✓ Valid providers pass")
    
    # Invalid providers
    assert validate_provider_name("unknown")[0] is False
    assert validate_provider_name("")[0] is False
    print("✓ Invalid providers rejected")
    
    # Valid models
    assert validate_model_name("gpt-4o")[0] is True
    assert validate_model_name("claude-3.5-sonnet")[0] is True
    print("✓ Valid model names pass")
    
    # Invalid models
    assert validate_model_name("")[0] is False
    assert validate_model_name("model@name!")[0] is False
    print("✓ Invalid model names rejected")
    
    print("✓ Provider/model validation tests passed\n")

if __name__ == "__main__":
    try:
        test_url_validation()
        test_file_validation()
        test_sanitization()
        test_chat_validation()
        test_provider_validation()
        
        print("=" * 50)
        print("ALL VALIDATION TESTS PASSED ✓")
        print("=" * 50)
        sys.exit(0)
    except AssertionError as e:
        print(f"\n✗ Test failed: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
