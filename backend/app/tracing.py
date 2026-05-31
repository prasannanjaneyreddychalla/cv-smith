"""LangSmith tracing configuration with sensitive data redaction"""

import os
from typing import Any, Dict

# Note: In newer versions of LangChain, custom tracers are not needed
# LangSmith handles tracing automatically when environment variables are set
# Sensitive data redaction should be handled at the application level


def configure_tracing() -> None:
    """
    Configure LangSmith tracing based on environment variables.
    Only enables tracing if LANGCHAIN_TRACING_V2 is set to 'true'.
    
    Note: In newer versions of LangChain, tracing is handled automatically
    by setting environment variables. Custom tracers for redaction are not
    supported in the same way. Sensitive data should be redacted at the
    application level before passing to LangChain.
    """
    if os.getenv("LANGCHAIN_TRACING_V2", "false").lower() == "true":
        # Set environment variables for LangSmith
        os.environ["LANGCHAIN_TRACING_V2"] = "true"
        
        if api_key := os.getenv("LANGCHAIN_API_KEY"):
            os.environ["LANGCHAIN_API_KEY"] = api_key
        
        if project := os.getenv("LANGCHAIN_PROJECT"):
            os.environ["LANGCHAIN_PROJECT"] = project
        else:
            os.environ["LANGCHAIN_PROJECT"] = "ai-cv-builder"
        
        if endpoint := os.getenv("LANGCHAIN_ENDPOINT"):
            os.environ["LANGCHAIN_ENDPOINT"] = endpoint
        
        print("✓ LangSmith tracing enabled")
        print("⚠ Note: Ensure sensitive data is redacted before passing to LangChain")
    else:
        print("✗ LangSmith tracing disabled (LANGCHAIN_TRACING_V2 not set)")
