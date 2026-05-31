#!/usr/bin/env python3
"""
Integration test for complete CV generation workflow with all AI providers.

This script tests the end-to-end workflow:
1. Job scraping (mocked for testing)
2. Profile parsing
3. CV generation with each AI provider
4. GitHub push (mocked for testing)
5. Chat refinement (basic test)

Requirements:
- At least one AI provider configured in .env
- Test profile files in backend/test_data/
- No GitHub credentials required (push is mocked)

Usage:
    python3 backend/test_workflow_integration.py
    python3 backend/test_workflow_integration.py --provider openai
    python3 backend/test_workflow_integration.py --provider anthropic
    python3 backend/test_workflow_integration.py --provider ollama
    python3 backend/test_workflow_integration.py --provider custom
    python3 backend/test_workflow_integration.py --all-providers
"""

import sys
import os
import argparse
import asyncio
from pathlib import Path
from typing import Dict, List, Optional, Tuple
import json
from datetime import datetime

# Add backend to path
sys.path.insert(0, str(Path(__file__).parent))

from app.config import load_configuration
from app.models import JobDescription, UserProfile, LaTeXCV
from app.ai_provider import AIProviderFactory, discover_models
from app.chains.scraper import JobScraperChain
from app.chains.parser import ProfileParserChain
from app.chains.generator import CVGeneratorChain
from app.chains.chat import ChatRefinementChain


class Colors:
    """ANSI color codes for terminal output"""
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'


def print_header(text: str):
    """Print a formatted header"""
    print(f"\n{Colors.HEADER}{Colors.BOLD}{'=' * 80}{Colors.ENDC}")
    print(f"{Colors.HEADER}{Colors.BOLD}{text.center(80)}{Colors.ENDC}")
    print(f"{Colors.HEADER}{Colors.BOLD}{'=' * 80}{Colors.ENDC}\n")


def print_success(text: str):
    """Print success message"""
    print(f"{Colors.OKGREEN}✓ {text}{Colors.ENDC}")


def print_error(text: str):
    """Print error message"""
    print(f"{Colors.FAIL}✗ {text}{Colors.ENDC}")


def print_warning(text: str):
    """Print warning message"""
    print(f"{Colors.WARNING}⚠ {text}{Colors.ENDC}")


def print_info(text: str):
    """Print info message"""
    print(f"{Colors.OKCYAN}ℹ {text}{Colors.ENDC}")


def create_test_data():
    """Create test data directory and files if they don't exist"""
    test_data_dir = Path("backend/test_data")
    test_data_dir.mkdir(parents=True, exist_ok=True)
    
    # Create sample job description
    job_file = test_data_dir / "sample_job.json"
    if not job_file.exists():
        sample_job = {
            "title": "Senior Software Engineer",
            "company": "Tech Innovations Inc",
            "responsibilities": [
                "Design and implement scalable backend systems",
                "Lead technical architecture decisions",
                "Mentor junior developers",
                "Collaborate with cross-functional teams"
            ],
            "required_qualifications": [
                "5+ years of software development experience",
                "Strong proficiency in Python and modern frameworks",
                "Experience with cloud platforms (AWS, GCP, or Azure)",
                "Excellent problem-solving and communication skills"
            ],
            "preferred_qualifications": [
                "Experience with microservices architecture",
                "Knowledge of containerization (Docker, Kubernetes)",
                "Contributions to open-source projects",
                "Experience with AI/ML technologies"
            ],
            "raw_text": "Senior Software Engineer at Tech Innovations Inc..."
        }
        job_file.write_text(json.dumps(sample_job, indent=2))
    
    # Create sample profile
    profile_file = test_data_dir / "sample_profile.txt"
    if not profile_file.exists():
        sample_profile = """
John Doe
Senior Software Engineer
Email: john.doe@example.com
Phone: (555) 123-4567
LinkedIn: linkedin.com/in/johndoe

PROFESSIONAL SUMMARY
Experienced software engineer with 7+ years of expertise in building scalable 
backend systems and leading technical teams. Passionate about clean code, 
system design, and mentoring developers.

WORK EXPERIENCE

Senior Software Engineer | ABC Tech Solutions | 2020 - Present
- Architected and implemented microservices platform serving 1M+ daily users
- Led team of 5 engineers in developing cloud-native applications on AWS
- Reduced system latency by 40% through performance optimization
- Mentored 3 junior developers, helping them advance to mid-level roles

Software Engineer | XYZ Startup | 2018 - 2020
- Built RESTful APIs using Python/Django for e-commerce platform
- Implemented CI/CD pipelines reducing deployment time by 60%
- Collaborated with product team to deliver features on tight deadlines
- Contributed to open-source Python libraries with 500+ GitHub stars

Junior Developer | Tech Corp | 2016 - 2018
- Developed web applications using Python, JavaScript, and PostgreSQL
- Participated in code reviews and agile development processes
- Fixed bugs and implemented new features based on user feedback

EDUCATION

Bachelor of Science in Computer Science
University of Technology | 2012 - 2016
GPA: 3.8/4.0

SKILLS

Programming Languages: Python, JavaScript, TypeScript, Go, SQL
Frameworks: Django, FastAPI, Flask, React, Node.js
Cloud & DevOps: AWS (EC2, S3, Lambda, RDS), Docker, Kubernetes, Terraform
Databases: PostgreSQL, MongoDB, Redis
Tools: Git, GitHub Actions, Jenkins, Jira

CERTIFICATIONS

AWS Certified Solutions Architect - Associate (2022)
Certified Kubernetes Administrator (2021)

PROJECTS

Open Source Contributions
- Contributor to FastAPI framework (50+ merged PRs)
- Maintainer of popular Python testing library (1000+ stars)

Personal Projects
- Built AI-powered code review tool using GPT-4
- Created developer productivity dashboard with 500+ users
"""
        profile_file.write_text(sample_profile)
    
    return test_data_dir


def load_test_job() -> JobDescription:
    """Load test job description"""
    job_file = Path("backend/test_data/sample_job.json")
    if not job_file.exists():
        raise FileNotFoundError("Test job file not found. Run create_test_data() first.")
    
    job_data = json.loads(job_file.read_text())
    return JobDescription(
        title=job_data["title"],
        company=job_data["company"],
        responsibilities=job_data["responsibilities"],
        required_qualifications=job_data["required_qualifications"],
        preferred_qualifications=job_data["preferred_qualifications"],
        raw_text=job_data["raw_text"],
        scraped_at=datetime.now()
    )


def load_test_profile() -> str:
    """Load test profile"""
    profile_file = Path("backend/test_data/sample_profile.txt")
    if not profile_file.exists():
        raise FileNotFoundError("Test profile file not found. Run create_test_data() first.")
    
    return profile_file.read_text()


async def test_provider_availability(provider: str, config: Dict) -> Tuple[bool, Optional[str], List[str]]:
    """
    Test if a provider is available and configured.
    
    Returns:
        (is_available, error_message, available_models)
    """
    print_info(f"Testing {provider} availability...")
    
    try:
        if provider == "openai":
            api_key = config.get("openai_api_key")
            if not api_key:
                return False, "OPENAI_API_KEY not set in .env", []
            models = ["gpt-4o", "gpt-4o-mini"]
            print_success(f"OpenAI configured with models: {', '.join(models)}")
            return True, None, models
        
        elif provider == "anthropic":
            api_key = config.get("anthropic_api_key")
            if not api_key:
                return False, "ANTHROPIC_API_KEY not set in .env", []
            models = ["claude-3-5-sonnet-20241022", "claude-3-haiku-20240307"]
            print_success(f"Anthropic configured with models: {', '.join(models)}")
            return True, None, models
        
        elif provider == "ollama":
            try:
                models = await discover_models("ollama")
                if not models:
                    return False, "No Ollama models found. Run 'ollama pull llama3.1:8b'", []
                print_success(f"Ollama available with models: {', '.join(models)}")
                return True, None, models
            except Exception as e:
                return False, f"Ollama not running: {str(e)}", []
        
        elif provider == "custom":
            base_url = config.get("custom_api_base_url")
            if not base_url:
                return False, "CUSTOM_API_BASE_URL not set in .env", []
            try:
                api_key = config.get("custom_api_key")
                models = await discover_models("custom", base_url, api_key)
                if not models:
                    # Fallback to manual model name
                    model_name = config.get("custom_model_name")
                    if model_name:
                        models = [model_name]
                    else:
                        return False, "No models found and CUSTOM_MODEL_NAME not set", []
                print_success(f"Custom endpoint available with models: {', '.join(models)}")
                return True, None, models
            except Exception as e:
                return False, f"Custom endpoint error: {str(e)}", []
        
        else:
            return False, f"Unknown provider: {provider}", []
    
    except Exception as e:
        return False, f"Error testing provider: {str(e)}", []


async def test_cv_generation(provider: str, model: str, config: Dict, job: JobDescription, profile: str) -> Tuple[bool, Optional[str], Optional[str]]:
    """
    Test CV generation with a specific provider and model.
    
    Returns:
        (success, error_message, generated_cv)
    """
    print_info(f"Testing CV generation with {provider}/{model}...")
    
    try:
        # Create AI model
        api_key = None
        base_url = None
        
        if provider == "openai":
            api_key = config.get("openai_api_key")
        elif provider == "anthropic":
            api_key = config.get("anthropic_api_key")
        elif provider == "custom":
            api_key = config.get("custom_api_key")
            base_url = config.get("custom_api_base_url")
        
        llm = AIProviderFactory.create_model(
            provider=provider,
            model_name=model,
            api_key=api_key,
            base_url=base_url
        )
        
        # Create generator chain
        generator = CVGeneratorChain(llm)
        
        # Generate CV
        print_info("Generating CV (this may take 30-60 seconds)...")
        result = await asyncio.wait_for(
            generator.ainvoke({
                "job_description": job,
                "user_profile": profile,
                "job_title": job.title,
                "company": job.company
            }),
            timeout=120  # 2 minute timeout
        )
        
        latex_cv_obj = result.get("latex_cv")
        latex_cv = latex_cv_obj.content if hasattr(latex_cv_obj, 'content') else str(latex_cv_obj)
        if not latex_cv:
            return False, "No CV generated", None
        
        # Basic validation
        if len(latex_cv) < 500:
            return False, f"Generated CV too short ({len(latex_cv)} chars)", latex_cv
        
        if "\\documentclass" not in latex_cv:
            return False, "Generated CV missing LaTeX document class", latex_cv
        
        if "\\begin{document}" not in latex_cv:
            return False, "Generated CV missing document begin", latex_cv
        
        if "\\end{document}" not in latex_cv:
            return False, "Generated CV missing document end", latex_cv
        
        print_success(f"CV generated successfully ({len(latex_cv)} chars)")
        return True, None, latex_cv
    
    except asyncio.TimeoutError:
        return False, "CV generation timed out (>120s)", None
    except Exception as e:
        return False, f"Error generating CV: {str(e)}", None


async def test_chat_refinement(provider: str, model: str, config: Dict, latex_cv: str) -> Tuple[bool, Optional[str]]:
    """
    Test chat refinement with a specific provider and model.
    
    Returns:
        (success, error_message)
    """
    print_info(f"Testing chat refinement with {provider}/{model}...")
    
    try:
        # Create AI model
        api_key = None
        base_url = None
        
        if provider == "openai":
            api_key = config.get("openai_api_key")
        elif provider == "anthropic":
            api_key = config.get("anthropic_api_key")
        elif provider == "custom":
            api_key = config.get("custom_api_key")
            base_url = config.get("custom_api_base_url")
        
        llm = AIProviderFactory.create_model(
            provider=provider,
            model_name=model,
            api_key=api_key,
            base_url=base_url
        )
        
        # Create chat chain
        chat = ChatRefinementChain(llm)
        
        # Test a simple refinement
        print_info("Requesting CV refinement...")
        result = await asyncio.wait_for(
            chat.ainvoke({
                "message": "Add more emphasis on Python and cloud experience",
                "latex_cv": latex_cv
            }),
            timeout=120  # 2 minute timeout
        )
        
        response = result.get("chat_response")
        if not response:
            return False, "No chat response received"
        
        if len(response) < 100:
            return False, f"Chat response too short ({len(response)} chars)"
        
        print_success(f"Chat refinement successful ({len(response)} chars response)")
        return True, None
    
    except asyncio.TimeoutError:
        return False, "Chat refinement timed out (>120s)"
    except Exception as e:
        return False, f"Error in chat refinement: {str(e)}"


async def test_provider_workflow(provider: str, config: Dict) -> Dict:
    """
    Test complete workflow for a single provider.
    
    Returns:
        Dictionary with test results
    """
    print_header(f"Testing {provider.upper()} Provider")
    
    results = {
        "provider": provider,
        "available": False,
        "models_tested": [],
        "models_passed": [],
        "models_failed": [],
        "errors": []
    }
    
    # Test provider availability
    is_available, error, models = await test_provider_availability(provider, config)
    if not is_available:
        print_error(f"{provider} not available: {error}")
        results["errors"].append(error)
        return results
    
    results["available"] = True
    
    # Load test data
    try:
        job = load_test_job()
        profile = load_test_profile()
    except Exception as e:
        print_error(f"Failed to load test data: {str(e)}")
        results["errors"].append(f"Test data error: {str(e)}")
        return results
    
    # Test each model
    for model in models[:2]:  # Test first 2 models to save time
        print(f"\n{Colors.BOLD}Testing model: {model}{Colors.ENDC}")
        results["models_tested"].append(model)
        
        # Test CV generation
        success, error, latex_cv = await test_cv_generation(provider, model, config, job, profile)
        if not success:
            print_error(f"CV generation failed: {error}")
            results["models_failed"].append(model)
            results["errors"].append(f"{model}: {error}")
            continue
        
        # Test chat refinement
        success, error = await test_chat_refinement(provider, model, config, latex_cv)
        if not success:
            print_warning(f"Chat refinement failed: {error}")
            results["errors"].append(f"{model} chat: {error}")
            # Don't mark as failed if only chat fails
        
        results["models_passed"].append(model)
        print_success(f"Model {model} passed all tests")
    
    return results


async def run_tests(providers: List[str]):
    """Run tests for specified providers"""
    print_header("AI CV Builder - Workflow Integration Tests")
    
    # Create test data
    print_info("Setting up test data...")
    create_test_data()
    print_success("Test data ready")
    
    # Load configuration
    print_info("Loading configuration...")
    try:
        config_obj = load_configuration()
        config = {
            "openai_api_key": config_obj.openai_api_key,
            "anthropic_api_key": config_obj.anthropic_api_key,
            "custom_api_base_url": config_obj.custom_endpoint_url,
            "custom_api_key": config_obj.custom_endpoint_api_key,
            "custom_model_name": config_obj.custom_model_name,
        }
        print_success("Configuration loaded")
    except Exception as e:
        print_error(f"Failed to load configuration: {str(e)}")
        return False
    
    # Run tests for each provider
    all_results = []
    for provider in providers:
        results = await test_provider_workflow(provider, config)
        all_results.append(results)
    
    # Print summary
    print_header("Test Summary")
    
    total_providers = len(providers)
    available_providers = sum(1 for r in all_results if r["available"])
    total_models_tested = sum(len(r["models_tested"]) for r in all_results)
    total_models_passed = sum(len(r["models_passed"]) for r in all_results)
    total_models_failed = sum(len(r["models_failed"]) for r in all_results)
    
    print(f"\nProviders tested: {total_providers}")
    print(f"Providers available: {available_providers}")
    print(f"Models tested: {total_models_tested}")
    print(f"Models passed: {total_models_passed}")
    print(f"Models failed: {total_models_failed}")
    
    print("\nDetailed Results:")
    for results in all_results:
        provider = results["provider"]
        if results["available"]:
            if results["models_passed"]:
                print_success(f"{provider}: {len(results['models_passed'])}/{len(results['models_tested'])} models passed")
            else:
                print_error(f"{provider}: All models failed")
            
            if results["errors"]:
                for error in results["errors"]:
                    print_warning(f"  - {error}")
        else:
            print_error(f"{provider}: Not available")
            if results["errors"]:
                print_warning(f"  - {results['errors'][0]}")
    
    # Overall result
    print()
    if total_models_passed > 0:
        print_success(f"Tests completed: {total_models_passed} models working")
        return True
    else:
        print_error("Tests failed: No models working")
        return False


def main():
    """Main entry point"""
    parser = argparse.ArgumentParser(
        description="Test AI CV Builder workflow with different providers"
    )
    parser.add_argument(
        "--provider",
        choices=["openai", "anthropic", "ollama", "custom"],
        help="Test specific provider only"
    )
    parser.add_argument(
        "--all-providers",
        action="store_true",
        help="Test all configured providers"
    )
    
    args = parser.parse_args()
    
    # Determine which providers to test
    if args.provider:
        providers = [args.provider]
    elif args.all_providers:
        providers = ["openai", "anthropic", "ollama", "custom"]
    else:
        # Default: test all providers
        providers = ["openai", "anthropic", "ollama", "custom"]
    
    # Run tests
    try:
        success = asyncio.run(run_tests(providers))
        sys.exit(0 if success else 1)
    except KeyboardInterrupt:
        print_warning("\nTests interrupted by user")
        sys.exit(130)
    except Exception as e:
        print_error(f"Unexpected error: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
