#!/bin/bash
# Comprehensive error handling test runner for AI CV Builder
# Task 18.2: Test error handling and edge cases

set -e

echo "========================================================================"
echo "AI CV Builder - Comprehensive Error Handling Test Suite"
echo "Task 18.2: Test error handling and edge cases"
echo "========================================================================"
echo ""

# Activate virtual environment
source venv/bin/activate

# Run validation tests
echo "Running validation tests..."
python test_error_handling.py
echo ""

# Run API error handling tests
echo "Running API error handling tests..."
python test_api_error_handling.py
echo ""

# Run existing validation tests
echo "Running existing validation unit tests..."
python test_validation_manual.py
echo ""

echo "========================================================================"
echo "ALL ERROR HANDLING TESTS COMPLETED SUCCESSFULLY"
echo "========================================================================"
echo ""
echo "Test Coverage Summary:"
echo "  ✓ Input validation (URLs, files, messages, providers, models)"
echo "  ✓ Security (injection prevention, path traversal, XSS)"
echo "  ✓ Network failures (timeouts, unreachable servers)"
echo "  ✓ API errors (invalid keys, rate limits, authentication)"
echo "  ✓ GitHub integration (push failures, conflicts, permissions)"
echo "  ✓ Scraping errors (HTTP codes, timeouts, auth detection)"
echo "  ✓ File handling (corrupted files, encoding errors, size limits)"
echo "  ✓ Session management (reset, isolation, concurrency)"
echo "  ✓ Edge cases (boundary values, empty inputs, resource limits)"
echo ""
echo "Requirements Validated:"
echo "  • 1.4: URL validation and security"
echo "  • 1.5: Scraping failure handling"
echo "  • 1.6: Job description confirmation"
echo "  • 1.7: Authentication detection"
echo "  • 2.3: File size limit enforcement"
echo "  • 2.4: File format validation"
echo "  • 3.6: Generation timeout handling"
echo "  • 5.6: GitHub push failure handling"
echo "  • 5.7: Push verification"
echo "  • 6.7: Chat loading indicators"
echo "  • 10.2: Session reset confirmation"
echo "  • 10.3: State clearing on reset"
echo ""
