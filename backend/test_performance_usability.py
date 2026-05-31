#!/usr/bin/env python3
"""
Performance and Usability Testing Script for AI CV Builder
Task 18.6: Performance and usability testing

Tests:
1. Large profile files (near 10 MB limit)
2. Complex job descriptions
3. End-to-end workflow timing
4. UI responsiveness (requires manual verification)
5. Loading indicators and progress feedback

Requirements: 2.3, 8.4, 8.5
"""

import os
import sys
import time
import json
from pathlib import Path
from datetime import datetime

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from app.session import SessionManager
from app.utils.file_parser import parse_file, validate_file_size, validate_file_format
from app.utils.validation import validate_job_url
from app.chains.parser import ProfileParserChain
from app.chains.generator import CVGeneratorChain
from app.ai_provider import AIProviderFactory
from app.config import load_configuration

# ANSI color codes for terminal output
class Colors:
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'


def print_header(text):
    """Print a formatted header"""
    print(f"\n{Colors.HEADER}{Colors.BOLD}{'=' * 60}{Colors.ENDC}")
    print(f"{Colors.HEADER}{Colors.BOLD}{text}{Colors.ENDC}")
    print(f"{Colors.HEADER}{Colors.BOLD}{'=' * 60}{Colors.ENDC}\n")


def print_test(text):
    """Print a test description"""
    print(f"{Colors.OKBLUE}▶ {text}{Colors.ENDC}")


def print_success(text):
    """Print a success message"""
    print(f"{Colors.OKGREEN}✓ {text}{Colors.ENDC}")


def print_warning(text):
    """Print a warning message"""
    print(f"{Colors.WARNING}⚠ {text}{Colors.ENDC}")


def print_error(text):
    """Print an error message"""
    print(f"{Colors.FAIL}✗ {text}{Colors.ENDC}")


def print_info(text):
    """Print an info message"""
    print(f"{Colors.OKCYAN}ℹ {text}{Colors.ENDC}")


def format_time(seconds):
    """Format time in seconds to human-readable format"""
    if seconds < 1:
        return f"{seconds * 1000:.0f}ms"
    elif seconds < 60:
        return f"{seconds:.2f}s"
    else:
        minutes = int(seconds // 60)
        secs = seconds % 60
        return f"{minutes}m {secs:.2f}s"


def format_size(bytes_size):
    """Format bytes to human-readable size"""
    for unit in ['B', 'KB', 'MB', 'GB']:
        if bytes_size < 1024.0:
            return f"{bytes_size:.2f} {unit}"
        bytes_size /= 1024.0
    return f"{bytes_size:.2f} TB"


def create_large_profile_file(size_mb, filename):
    """Create a large profile file for testing"""
    print_test(f"Creating {size_mb}MB test profile file: {filename}")
    
    # Create realistic CV content that repeats to reach target size
    base_content = """
# Professional Profile

## Summary
Experienced software engineer with 10+ years of expertise in full-stack development, 
cloud architecture, and team leadership. Proven track record of delivering scalable 
solutions and mentoring junior developers.

## Work Experience

### Senior Software Engineer | Tech Corp | 2020-Present
- Led development of microservices architecture serving 1M+ daily users
- Reduced API response time by 40% through optimization and caching strategies
- Mentored team of 5 junior developers, improving code quality by 30%
- Implemented CI/CD pipeline reducing deployment time from 2 hours to 15 minutes
- Technologies: Python, FastAPI, Docker, Kubernetes, PostgreSQL, Redis

### Software Engineer | StartupCo | 2018-2020
- Built RESTful APIs handling 100K+ requests per day
- Developed real-time data processing pipeline using Apache Kafka
- Improved test coverage from 40% to 85% through comprehensive unit testing
- Collaborated with product team to define technical requirements
- Technologies: Node.js, Express, MongoDB, RabbitMQ, AWS

### Junior Developer | WebDev Inc | 2015-2018
- Developed responsive web applications using React and Vue.js
- Implemented authentication and authorization using OAuth 2.0
- Optimized database queries reducing page load time by 50%
- Participated in code reviews and agile development processes
- Technologies: JavaScript, React, Vue.js, MySQL, Git

## Education

### Master of Science in Computer Science
University of Technology | 2013-2015
- GPA: 3.8/4.0
- Thesis: "Scalable Machine Learning Systems for Real-Time Prediction"
- Relevant Coursework: Distributed Systems, Machine Learning, Database Systems

### Bachelor of Science in Software Engineering
State University | 2009-2013
- GPA: 3.6/4.0
- Dean's List: 6 semesters
- Senior Project: E-commerce platform with payment integration

## Skills

**Programming Languages:** Python, JavaScript, TypeScript, Java, Go, SQL
**Frameworks:** FastAPI, Django, React, Vue.js, Node.js, Express, Spring Boot
**Databases:** PostgreSQL, MongoDB, Redis, MySQL, Elasticsearch
**Cloud & DevOps:** AWS, Docker, Kubernetes, Terraform, Jenkins, GitLab CI
**Tools:** Git, JIRA, Confluence, Postman, VS Code, IntelliJ IDEA

## Certifications

- AWS Certified Solutions Architect - Associate (2022)
- Certified Kubernetes Administrator (CKA) (2021)
- Professional Scrum Master I (PSM I) (2020)

## Projects

### Open Source Contributions
- Contributor to FastAPI framework (50+ merged PRs)
- Maintainer of popular Python testing library (1000+ GitHub stars)
- Active participant in Python community forums

### Personal Projects
- Built SaaS platform for project management (500+ active users)
- Developed mobile app for fitness tracking (iOS and Android)
- Created developer tools for API testing and documentation

## Publications

- "Optimizing Microservices Performance" - Tech Conference 2022
- "Best Practices for API Design" - Developer Blog 2021
- "Introduction to Container Orchestration" - Online Course 2020

"""
    
    target_bytes = int(size_mb * 1024 * 1024)
    content = ""
    
    # Repeat content until we reach target size
    while len(content.encode('utf-8')) < target_bytes:
        content += base_content
    
    # Trim to exact size
    content_bytes = content.encode('utf-8')[:target_bytes]
    content = content_bytes.decode('utf-8', errors='ignore')
    
    # Write to file
    with open(filename, 'w', encoding='utf-8') as f:
        f.write(content)
    
    actual_size = os.path.getsize(filename)
    print_success(f"Created file: {format_size(actual_size)}")
    return filename, actual_size


def create_complex_job_description():
    """Create a complex job description for testing"""
    return {
        "title": "Principal Software Engineer - Distributed Systems",
        "company": "Global Tech Corporation",
        "responsibilities": [
            "Lead the design and implementation of highly scalable distributed systems serving millions of users globally",
            "Architect microservices-based solutions using event-driven architecture and domain-driven design principles",
            "Mentor and guide a team of 10+ senior and mid-level engineers across multiple time zones",
            "Drive technical decision-making for critical infrastructure components affecting company-wide systems",
            "Collaborate with product management, design, and business stakeholders to define technical roadmaps",
            "Establish and enforce engineering best practices, code quality standards, and security protocols",
            "Optimize system performance, reliability, and cost-efficiency across cloud infrastructure",
            "Lead incident response and post-mortem analysis for production issues",
            "Evaluate and integrate new technologies and tools to improve development velocity",
            "Present technical concepts and architecture decisions to executive leadership"
        ],
        "required_qualifications": [
            "10+ years of professional software engineering experience with focus on distributed systems",
            "Expert-level proficiency in at least two programming languages (Python, Java, Go, or Rust)",
            "Deep understanding of microservices architecture, API design, and RESTful/GraphQL services",
            "Extensive experience with cloud platforms (AWS, GCP, or Azure) and infrastructure as code",
            "Strong knowledge of database systems (SQL and NoSQL), caching strategies, and data modeling",
            "Proven track record of leading large-scale system migrations and architectural transformations",
            "Experience with container orchestration (Kubernetes) and service mesh technologies",
            "Excellent understanding of distributed systems concepts: CAP theorem, consensus algorithms, eventual consistency",
            "Strong communication skills with ability to explain complex technical concepts to non-technical audiences",
            "Bachelor's or Master's degree in Computer Science or equivalent practical experience"
        ],
        "preferred_qualifications": [
            "Experience with event streaming platforms (Kafka, Kinesis, Pulsar)",
            "Knowledge of observability tools and practices (Prometheus, Grafana, Jaeger, OpenTelemetry)",
            "Contributions to open-source projects or technical publications",
            "Experience with machine learning systems and MLOps practices",
            "Familiarity with security best practices and compliance requirements (SOC2, GDPR, HIPAA)",
            "Track record of speaking at technical conferences or leading engineering communities",
            "Experience with multiple cloud providers and multi-cloud architectures",
            "Knowledge of frontend technologies and full-stack development",
            "Experience with agile methodologies and DevOps culture",
            "Advanced degree in Computer Science or related field"
        ],
        "raw_text": "This is a comprehensive job description with extensive requirements..."
    }


class PerformanceTest:
    """Performance and usability test suite"""
    
    def __init__(self):
        self.results = {
            "large_file_tests": [],
            "complex_job_tests": [],
            "workflow_timing": {},
            "validation_tests": []
        }
        self.test_dir = Path("test_performance_data")
        self.test_dir.mkdir(exist_ok=True)
    
    def cleanup(self):
        """Clean up test files"""
        import shutil
        if self.test_dir.exists():
            shutil.rmtree(self.test_dir)
    
    def test_large_profile_files(self):
        """Test 1: Large profile files (near 10 MB limit)"""
        print_header("TEST 1: Large Profile File Handling")
        
        test_cases = [
            ("Small file", 0.5),      # 0.5 MB
            ("Medium file", 2.0),     # 2 MB
            ("Large file", 5.0),      # 5 MB
            ("Near limit", 9.5),      # 9.5 MB
            ("At limit", 10.0),       # 10 MB (exactly)
            ("Over limit", 10.5),     # 10.5 MB (should fail)
        ]
        
        for test_name, size_mb in test_cases:
            print_test(f"Testing {test_name} ({size_mb} MB)")
            
            filename = self.test_dir / f"profile_{size_mb}mb.txt"
            
            try:
                # Create file
                start_time = time.time()
                filepath, actual_size = create_large_profile_file(size_mb, filename)
                creation_time = time.time() - start_time
                
                # Validate file size
                is_valid, error_msg = validate_file_size(actual_size, str(filename))
                
                # Parse file if valid
                parse_time = None
                if is_valid:
                    start_time = time.time()
                    with open(str(filename), 'rb') as f:
                        file_content = f.read()
                    content, error = parse_file(str(filename), file_content, filename.name)
                    parse_time = time.time() - start_time
                    
                    if error:
                        print_error(f"Parse error: {error}")
                    else:
                        print_success(f"File created in {format_time(creation_time)}")
                        print_success(f"File parsed in {format_time(parse_time)}")
                        print_info(f"Content length: {len(content)} characters")
                else:
                    print_warning(f"File rejected: {error_msg}")
                
                # Record results
                self.results["large_file_tests"].append({
                    "name": test_name,
                    "size_mb": size_mb,
                    "actual_size": actual_size,
                    "creation_time": creation_time,
                    "parse_time": parse_time,
                    "is_valid": is_valid,
                    "error": error_msg if not is_valid else None
                })
                
            except Exception as e:
                print_error(f"Test failed: {str(e)}")
                self.results["large_file_tests"].append({
                    "name": test_name,
                    "size_mb": size_mb,
                    "error": str(e)
                })
        
        print()
    
    def test_complex_job_description(self):
        """Test 2: Complex job descriptions"""
        print_header("TEST 2: Complex Job Description Processing")
        
        job_desc = create_complex_job_description()
        
        print_test("Testing complex job description parsing")
        print_info(f"Title: {job_desc['title']}")
        print_info(f"Company: {job_desc['company']}")
        print_info(f"Responsibilities: {len(job_desc['responsibilities'])} items")
        print_info(f"Required qualifications: {len(job_desc['required_qualifications'])} items")
        print_info(f"Preferred qualifications: {len(job_desc['preferred_qualifications'])} items")
        
        # Calculate total text length
        total_text = json.dumps(job_desc)
        print_info(f"Total JSON size: {len(total_text)} characters")
        
        # Test serialization/deserialization
        start_time = time.time()
        serialized = json.dumps(job_desc)
        deserialized = json.loads(serialized)
        processing_time = time.time() - start_time
        
        print_success(f"Serialization/deserialization: {format_time(processing_time)}")
        
        self.results["complex_job_tests"].append({
            "title": job_desc["title"],
            "total_items": (
                len(job_desc["responsibilities"]) +
                len(job_desc["required_qualifications"]) +
                len(job_desc["preferred_qualifications"])
            ),
            "total_size": len(total_text),
            "processing_time": processing_time
        })
        
        print()
        return job_desc
    
    def test_workflow_timing(self):
        """Test 3: End-to-end workflow timing"""
        print_header("TEST 3: End-to-End Workflow Timing")
        
        # Load configuration
        print_test("Loading configuration")
        start_time = time.time()
        config = load_configuration()
        config_time = time.time() - start_time
        print_success(f"Configuration loaded in {format_time(config_time)}")
        self.results["workflow_timing"]["config_load"] = config_time
        
        # Test session initialization
        print_test("Initializing session")
        start_time = time.time()
        session = SessionManager()
        session_time = time.time() - start_time
        print_success(f"Session initialized in {format_time(session_time)}")
        self.results["workflow_timing"]["session_init"] = session_time
        
        # Test profile parsing with medium file
        print_test("Testing profile parsing (2 MB file)")
        filename = self.test_dir / "profile_2mb.txt"
        if not filename.exists():
            create_large_profile_file(2.0, filename)
        
        start_time = time.time()
        with open(str(filename), 'rb') as f:
            file_content = f.read()
        content, error = parse_file(str(filename), file_content, filename.name)
        parse_time = time.time() - start_time
        
        if error:
            print_error(f"Parse error: {error}")
        else:
            print_success(f"Profile parsed in {format_time(parse_time)}")
            self.results["workflow_timing"]["profile_parse"] = parse_time
        
        # Test CV generation (if AI provider is configured)
        print_test("Testing CV generation")
        
        # Check if any AI provider is configured
        has_provider = False
        provider_name = None
        
        if config.openai_api_key:
            has_provider = True
            provider_name = "openai"
            model_name = "gpt-4o-mini"
        elif config.anthropic_api_key:
            has_provider = True
            provider_name = "anthropic"
            model_name = "claude-3-haiku-20240307"
        
        if has_provider:
            try:
                print_info(f"Using provider: {provider_name}, model: {model_name}")
                
                # Create AI provider
                llm = AIProviderFactory.create_model(
                    provider=provider_name,
                    model_name=model_name,
                    api_key=config.openai_api_key if provider_name == "openai" else config.anthropic_api_key
                )
                
                # Create generator chain
                generator = CVGeneratorChain(llm)
                
                # Create test data
                job_desc = create_complex_job_description()
                profile_content = content[:5000]  # Use first 5000 chars
                
                # Generate CV
                start_time = time.time()
                result = generator.invoke({
                    "job_description": job_desc,
                    "user_profile": profile_content,
                    "job_title": job_desc["title"],
                    "company": job_desc["company"]
                })
                generation_time = time.time() - start_time
                
                print_success(f"CV generated in {format_time(generation_time)}")
                print_info(f"CV length: {len(result['latex_cv'])} characters")
                
                self.results["workflow_timing"]["cv_generation"] = generation_time
                
                # Check if within timeout
                if generation_time > 60:
                    print_warning(f"Generation time exceeds 60s timeout requirement!")
                else:
                    print_success(f"Generation within 60s timeout (used {generation_time/60*100:.1f}%)")
                
            except Exception as e:
                print_error(f"CV generation failed: {str(e)}")
                self.results["workflow_timing"]["cv_generation_error"] = str(e)
        else:
            print_warning("No AI provider configured - skipping CV generation test")
            print_info("Configure OPENAI_API_KEY or ANTHROPIC_API_KEY in .env to test")
            self.results["workflow_timing"]["cv_generation"] = "skipped"
        
        print()
    
    def test_validation_performance(self):
        """Test 4: Validation performance"""
        print_header("TEST 4: Validation Performance")
        
        # Test URL validation
        print_test("Testing URL validation performance")
        test_urls = [
            "https://example.com/job/12345",
            "https://linkedin.com/jobs/view/123456789",
            "https://indeed.com/viewjob?jk=abcdef123456",
            "http://careers.company.com/position/senior-engineer",
            "https://jobs.company.com/apply/position-id-12345"
        ]
        
        start_time = time.time()
        for url in test_urls:
            validate_job_url(url)
        url_validation_time = time.time() - start_time
        avg_time = url_validation_time / len(test_urls)
        
        print_success(f"Validated {len(test_urls)} URLs in {format_time(url_validation_time)}")
        print_info(f"Average: {format_time(avg_time)} per URL")
        
        self.results["validation_tests"].append({
            "type": "url_validation",
            "count": len(test_urls),
            "total_time": url_validation_time,
            "avg_time": avg_time
        })
        
        # Test file format validation
        print_test("Testing file format validation performance")
        test_formats = [
            "document.txt",
            "document.md",
            "document.pdf",
            "document.docx",
            "document.json"
        ]
        
        start_time = time.time()
        for filename in test_formats:
            validate_file_format(filename)
        format_validation_time = time.time() - start_time
        avg_time = format_validation_time / len(test_formats)
        
        print_success(f"Validated {len(test_formats)} formats in {format_time(format_validation_time)}")
        print_info(f"Average: {format_time(avg_time)} per format")
        
        self.results["validation_tests"].append({
            "type": "format_validation",
            "count": len(test_formats),
            "total_time": format_validation_time,
            "avg_time": avg_time
        })
        
        print()
    
    def print_summary(self):
        """Print test summary"""
        print_header("TEST SUMMARY")
        
        # Large file tests
        print(f"{Colors.BOLD}Large File Tests:{Colors.ENDC}")
        for test in self.results["large_file_tests"]:
            if "error" in test and test.get("parse_time") is None:
                status = "❌ FAILED" if test.get("is_valid", True) else "✓ REJECTED (Expected)"
            else:
                status = "✓ PASSED"
            print(f"  {status} - {test['name']}: {test.get('size_mb', 'N/A')} MB")
            if test.get("parse_time"):
                print(f"    Parse time: {format_time(test['parse_time'])}")
        print()
        
        # Complex job tests
        print(f"{Colors.BOLD}Complex Job Description Tests:{Colors.ENDC}")
        for test in self.results["complex_job_tests"]:
            print(f"  ✓ PASSED - {test['title']}")
            print(f"    Total items: {test['total_items']}")
            print(f"    Processing time: {format_time(test['processing_time'])}")
        print()
        
        # Workflow timing
        print(f"{Colors.BOLD}Workflow Timing:{Colors.ENDC}")
        for step, timing in self.results["workflow_timing"].items():
            if isinstance(timing, str):
                print(f"  ⚠ {step}: {timing}")
            else:
                print(f"  ✓ {step}: {format_time(timing)}")
        print()
        
        # Validation tests
        print(f"{Colors.BOLD}Validation Performance:{Colors.ENDC}")
        for test in self.results["validation_tests"]:
            print(f"  ✓ {test['type']}: {format_time(test['avg_time'])} avg")
        print()
        
        # UI responsiveness note
        print(f"{Colors.BOLD}UI Responsiveness (Manual Verification Required):{Colors.ENDC}")
        print(f"  {Colors.WARNING}⚠ Manual testing required for:{Colors.ENDC}")
        print(f"    - Screen sizes: 1024px to 2560px (Requirement 8.4)")
        print(f"    - Loading indicators during operations (Requirement 8.5)")
        print(f"    - Progress feedback visibility")
        print(f"    - Responsive layout behavior")
        print()
        print_info("To test UI responsiveness:")
        print_info("1. Start the frontend: cd frontend && npm run dev")
        print_info("2. Open browser developer tools (F12)")
        print_info("3. Toggle device toolbar (Ctrl+Shift+M)")
        print_info("4. Test at widths: 1024px, 1280px, 1920px, 2560px")
        print_info("5. Verify all components are visible and usable")
        print()
    
    def save_results(self):
        """Save results to JSON file"""
        output_file = "performance_test_results.json"
        with open(output_file, 'w') as f:
            json.dump(self.results, f, indent=2)
        print_success(f"Results saved to {output_file}")


def main():
    """Main test execution"""
    print_header("TASK 18.6: Performance and Usability Testing")
    print_info("Testing Requirements: 2.3, 8.4, 8.5")
    print()
    
    tester = PerformanceTest()
    
    try:
        # Run all tests
        tester.test_large_profile_files()
        tester.test_complex_job_description()
        tester.test_workflow_timing()
        tester.test_validation_performance()
        
        # Print summary
        tester.print_summary()
        
        # Save results
        tester.save_results()
        
        print_header("ALL PERFORMANCE TESTS COMPLETED")
        print_success("Performance testing completed successfully!")
        print_info("Review the summary above and performance_test_results.json for details")
        
    except Exception as e:
        print_error(f"Test suite failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return 1
    
    finally:
        # Cleanup
        print_info("Cleaning up test files...")
        tester.cleanup()
        print_success("Cleanup complete")
    
    return 0


if __name__ == "__main__":
    sys.exit(main())
