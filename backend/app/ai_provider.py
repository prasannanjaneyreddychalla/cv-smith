"""AI provider abstraction and factory"""

from typing import Optional
from langchain_core.language_models import BaseChatModel
from langchain_openai import ChatOpenAI
from langchain_anthropic import ChatAnthropic
from langchain_ollama import ChatOllama


class AIProviderFactory:
    """Factory for creating LangChain chat models"""
    
    @staticmethod
    def create_model(
        provider: str,
        model_name: str,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        timeout: int = 60
    ) -> BaseChatModel:
        """
        Create a LangChain chat model instance.
        
        Args:
            provider: Provider name (openai, anthropic, ollama, custom)
            model_name: Model identifier
            api_key: API key (required for openai, anthropic, custom)
            base_url: Base URL (required for custom, optional for ollama)
            timeout: Request timeout in seconds (default: 60)
        
        Returns:
            BaseChatModel instance
        
        Raises:
            ValueError: If provider is unsupported or required parameters are missing
        """
        provider = provider.lower()
        
        if provider == "openai":
            if not api_key:
                raise ValueError("API key is required for OpenAI provider")
            return ChatOpenAI(
                model=model_name,
                api_key=api_key,
                timeout=timeout,
                temperature=0.7
            )
        
        elif provider == "anthropic":
            if not api_key:
                raise ValueError("API key is required for Anthropic provider")
            return ChatAnthropic(
                model=model_name,
                api_key=api_key,
                timeout=timeout,
                temperature=0.7
            )
        
        elif provider == "ollama":
            base_url = base_url or "http://localhost:11434"
            return ChatOllama(
                model=model_name,
                base_url=base_url,
                timeout=timeout,
                temperature=0.7
            )
        
        elif provider == "custom":
            if not base_url:
                raise ValueError("Base URL is required for custom provider")
            # Custom OpenAI-compatible endpoint
            return ChatOpenAI(
                model=model_name,
                api_key=api_key or "dummy",  # Some endpoints don't require auth
                base_url=base_url,
                timeout=timeout,
                temperature=0.7
            )
        
        else:
            raise ValueError(f"Unsupported provider: {provider}. Supported: openai, anthropic, ollama, custom")


# Predefined model lists for known providers
PREDEFINED_MODELS = {
    "openai": ["gpt-4o", "gpt-4o-mini", "gpt-4-turbo", "gpt-3.5-turbo"],
    "anthropic": ["claude-3-5-sonnet-20241022", "claude-3-haiku-20240307", "claude-3-opus-20240229"]
}



async def discover_models(
    provider: str,
    base_url: Optional[str] = None,
    api_key: Optional[str] = None,
    timeout: int = 5
) -> list[str]:
    """
    Discover available models for a provider.
    
    Args:
        provider: Provider name (ollama, custom)
        base_url: Base URL for the provider
        api_key: API key (for custom endpoints)
        timeout: Request timeout in seconds
    
    Returns:
        List of available model names
    """
    import httpx
    
    provider = provider.lower()
    
    if provider == "ollama":
        try:
            base_url = base_url or "http://localhost:11434"
            async with httpx.AsyncClient(timeout=timeout) as client:
                response = await client.get(f"{base_url}/api/tags")
                response.raise_for_status()
                data = response.json()
                return [model["name"] for model in data.get("models", [])]
        except Exception as e:
            print(f"Failed to discover Ollama models: {e}")
            return []
    
    elif provider == "custom":
        if not base_url:
            return []
        
        try:
            headers = {}
            if api_key:
                headers["Authorization"] = f"Bearer {api_key}"
            
            async with httpx.AsyncClient(timeout=timeout) as client:
                response = await client.get(f"{base_url}/v1/models", headers=headers)
                response.raise_for_status()
                data = response.json()
                return [model["id"] for model in data.get("data", [])]
        except Exception as e:
            print(f"Failed to discover custom endpoint models: {e}")
            return []
    
    elif provider in PREDEFINED_MODELS:
        return PREDEFINED_MODELS[provider]
    
    else:
        return []
