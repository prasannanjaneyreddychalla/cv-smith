#!/usr/bin/env python3
"""
Simple integration test for AI providers without complex dependencies.

This script tests CV generation with all configured AI providers.

Usage:
    python3 backend/test_ai_providers_simple.py
"""

import sys
import os
import asyncio
from pathlib import Path
from typing import Optional, Tuple
from datetime import datetime

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent))

from dotenv import load_dotenv

# Load environment
load_dotenv()

# Import AI provider factory
from app.ai_provider import AIProviderFactory, discover_models


class Colors:
    """ANSI color codes"""
    HEADER = '\033[95m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'


def print_header(text: str):
    print(f"\n{Colors.HEADER}{Colors.BOLD}{'=' * 80}{Colors.ENDC}")
    print(f"{Colors.HEADER}{Colors.BOLD}{text.center(80)}{Colors.ENDC}")
    print(f"{Colors.HEADER}{Colors.BOLD}{'=' * 80}{Colors.ENDC}\n")


def print_success(text: str):
    print(f"{Colors.OKGREEN}✓ {text}{Colors.ENDC}")


def print_error(text: str):
    print(f"{Colors.FAIL}✗ {text}{Colors.ENDC}")


def print_warning(text: str):
    print(f"{Colors.WARNING}⚠ {text}{Colors.ENDC}")


def print_info(text: str):
    print(f"ℹ {text}")


# Test data
SAMPLE_JOB_DESCRIPTION = """
Senior Software Engineer at Tech Innovations Inc

Responsibilities:
- Design and implement scalable backend systems
- Lead technical architecture decisions
- Mentor junior developers
- Collaborate with cross-functional teams

Required Qualifications:
- 5+ years of software development experience
- Strong proficiency in Python and modern frameworks
- Experience with cloud platforms (AWS, GCP, or Azure)
- Excellent problem-solving and communication skills

Preferred Qualifications:
- Experience with microservices architecture
- Knowledge of containerization (Docker, Kubernetes)
- Contributions to open-source projects
"""

SAMPLE_USER_PROFILE = """
John Doe
Senior Software Engineer
Email: john.doe@example.com

PROFESSIONAL SUMMARY
Experienced software engineer with 7+ years of expertise in building scalable 
backend systems and leading technical teams.

WORK EXPERIENCE

Senior Software Engineer | ABC Tech Solutions | 2020 - Present
- Architected and implemented microservices platform serving 1M+ daily users
- Led team of 5 engineers in developing cloud-native applications on AWS
- Reduced system latency by 40% through performance optimization

Software Engineer | XYZ Startup | 2018 - 2020
- Built RESTful APIs using Python/Django for e-commerce platform
- Implemented CI/CD pipelines reducing deployment time by 60%

EDUCATION
Bachelor of Science in Computer Science
University of Technology | 2012 - 2016

SKILLS
Programming Languages: Python, JavaScript, TypeScript, Go, SQL
Frameworks: Django, FastAPI, Flask, React
Cloud & DevOps: AWS, Docker, Kubernetes
"""

LATEX_TEMPLATE = r"""
\documentclass[11pt,a4paper]{article}
\usepackage[utf8]{inputenc}
\usepackage[T1]{fontenc}
\usepackage{geometry}
\usepackage{enumitem}
\usepackage{hyperref}

\geometry{margin=1in}
\setlist{nosep}

\begin{document}

% Generate CV content here based on job description and user profile

\end{document}
"""


async def test_provider(provider: str, model: str, api_key: Optional[str] = None, base_url: Optional[str] = None) -> Tuple[bool, str]:
    """Test a specific provider and model"""
    try:
        print_info(f"Testing {provider}/{model}...")
        
        # Create model
        llm = AIProviderFactory.create_model(
            provider=provider,
            model_name=model,
            api_key=api_key,
            base_url=base_url,
            timeout=120
        )
        
        # Create simple prompt
        from langchain_core.prompts import ChatPromptTemplate
        from langchain_core.output_parsers import StrOutputParser
        
        prompt = ChatPromptTemplate.from_messages([
            ("system", """You are an expert CV writer. Generate a LaTeX CV based on the job description and user profile.

JOB DESCRIPTION:
{job_description}

USER PROFILE:
{user_profile}

TEMPLATE:
{template}

Generate a complete, compilable LaTeX CV. Output ONLY the LaTeX code."""),
            ("user", "Generate the CV now.")
        ])
        
        chain = prompt | llm | StrOutputParser()
        
        # Generate CV
        print_info("Generating CV (may take 30-60 seconds)...")
        result = await asyncio.wait_for(
            chain.ainvoke({
                "job_description": SAMPLE_JOB_DESCRIPTION,
                "user_profile": SAMPLE_USER_PROFILE,
                "template": LATEX_TEMPLATE
            }),
            timeout=120
        )
        
        # Validate result
        if not result or len(result) < 500:
            return False, f"Generated CV too short ({len(result) if result else 0} chars)"
        
        if "\\documentclass" not in result:
            return False, "Missing LaTeX document class"
        
        if "\\begin{document}" not in result:
            return False, "Missing document begin"
        
        print_success(f"CV generated successfully ({len(result)} chars)")
        return True, "Success"
        
    except asyncio.TimeoutError:
        return False, "Timeout (>120s)"
    except Exception as e:
        return False, f"Error: {str(e)}"


async def test_openai():
    """Test OpenAI provider"""
    print_header("Testing OpenAI")
    
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        print_warning("OPENAI_API_KEY not set - skipping")
        return {"tested": 0, "passed": 0, "failed": 0}
    
    models = ["gpt-4o-mini", "gpt-4o"]
    results = {"tested": 0, "passed": 0, "failed": 0}
    
    for model in models:
        results["tested"] += 1
        success, message = await test_provider("openai", model, api_key)
        if success:
            results["passed"] += 1
            print_success(f"{model}: {message}")
        else:
            results["failed"] += 1
            print_error(f"{model}: {message}")
    
    return results


async def test_anthropic():
    """Test Anthropic provider"""
    print_header("Testing Anthropic")
    
    api_key = os.getenv("ANTHROPIC_API_KEY")
    if not api_key:
        print_warning("ANTHROPIC_API_KEY not set - skipping")
        return {"tested": 0, "passed": 0, "failed": 0}
    
    models = ["claude-3-haiku-20240307", "claude-3-5-sonnet-20241022"]
    results = {"tested": 0, "passed": 0, "failed": 0}
    
    for model in models:
        results["tested"] += 1
        success, message = await test_provider("anthropic", model, api_key)
        if success:
            results["passed"] += 1
            print_success(f"{model}: {message}")
        else:
            results["failed"] += 1
            print_error(f"{model}: {message}")
    
    return results


async def test_ollama():
    """Test Ollama provider"""
    print_header("Testing Ollama")
    
    try:
        models = await discover_models("ollama")
        if not models:
            print_warning("No Ollama models found - skipping")
            print_info("Install Ollama and run: ollama pull llama3.1:8b")
            return {"tested": 0, "passed": 0, "failed": 0}
        
        print_info(f"Found models: {', '.join(models)}")
        results = {"tested": 0, "passed": 0, "failed": 0}
        
        # Test first model only to save time
        model = models[0]
        results["tested"] += 1
        success, message = await test_provider("ollama", model)
        if success:
            results["passed"] += 1
            print_success(f"{model}: {message}")
        else:
            results["failed"] += 1
            print_error(f"{model}: {message}")
        
        return results
        
    except Exception as e:
        print_warning(f"Ollama not available: {str(e)}")
        return {"tested": 0, "passed": 0, "failed": 0}


async def test_custom():
    """Test custom endpoint"""
    print_header("Testing Custom Endpoint")
    
    base_url = os.getenv("CUSTOM_API_BASE_URL")
    if not base_url:
        print_warning("CUSTOM_API_BASE_URL not set - skipping")
        return {"tested": 0, "passed": 0, "failed": 0}
    
    api_key = os.getenv("CUSTOM_API_KEY")
    model_name = os.getenv("CUSTOM_MODEL_NAME")
    
    try:
        # Try to discover models
        models = await discover_models("custom", base_url, api_key)
        if not models and model_name:
            models = [model_name]
        
        if not models:
            print_warning("No models found and CUSTOM_MODEL_NAME not set - skipping")
            return {"tested": 0, "passed": 0, "failed": 0}
        
        print_info(f"Found models: {', '.join(models)}")
        results = {"tested": 0, "passed": 0, "failed": 0}
        
        # Test first model
        model = models[0]
        results["tested"] += 1
        success, message = await test_provider("custom", model, api_key, base_url)
        if success:
            results["passed"] += 1
            print_success(f"{model}: {message}")
        else:
            results["failed"] += 1
            print_error(f"{model}: {message}")
        
        return results
        
    except Exception as e:
        print_warning(f"Custom endpoint error: {str(e)}")
        return {"tested": 0, "passed": 0, "failed": 0}


async def main():
    """Main test runner"""
    print_header("AI CV Builder - Provider Integration Tests")
    
    # Test all providers
    openai_results = await test_openai()
    anthropic_results = await test_anthropic()
    ollama_results = await test_ollama()
    custom_results = await test_custom()
    
    # Summary
    print_header("Test Summary")
    
    total_tested = sum(r["tested"] for r in [openai_results, anthropic_results, ollama_results, custom_results])
    total_passed = sum(r["passed"] for r in [openai_results, anthropic_results, ollama_results, custom_results])
    total_failed = sum(r["failed"] for r in [openai_results, anthropic_results, ollama_results, custom_results])
    
    print(f"\nTotal models tested: {total_tested}")
    print(f"Total passed: {total_passed}")
    print(f"Total failed: {total_failed}")
    
    print("\nProvider Results:")
    for name, results in [("OpenAI", openai_results), ("Anthropic", anthropic_results), 
                          ("Ollama", ollama_results), ("Custom", custom_results)]:
        if results["tested"] > 0:
            print_success(f"{name}: {results['passed']}/{results['tested']} passed")
        else:
            print_warning(f"{name}: Not tested (not configured)")
    
    print()
    if total_passed > 0:
        print_success(f"Tests completed: {total_passed} models working")
        return True
    elif total_tested == 0:
        print_warning("No providers configured - please set API keys in .env")
        print_info("See .env.example for configuration instructions")
        return False
    else:
        print_error("All tests failed")
        return False


if __name__ == "__main__":
    try:
        success = asyncio.run(main())
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print_warning("\nTests interrupted by user")
        sys.exit(130)
    except Exception as e:
        print_error(f"Unexpected error: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
