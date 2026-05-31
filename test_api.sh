#!/bin/bash

# API Testing Script for AI CV Builder
# Tests all major endpoints to verify the backend is working

BASE_URL="http://127.0.0.1:8000"

echo "=========================================="
echo "AI CV Builder - API Test Suite"
echo "=========================================="
echo ""

# Colors
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Test counter
PASSED=0
FAILED=0

# Function to test endpoint
test_endpoint() {
    local name="$1"
    local method="$2"
    local endpoint="$3"
    local data="$4"
    
    echo -n "Testing $name... "
    
    if [ "$method" = "GET" ]; then
        response=$(curl -s -w "\n%{http_code}" "$BASE_URL$endpoint")
    else
        response=$(curl -s -w "\n%{http_code}" -X "$method" "$BASE_URL$endpoint" \
            -H "Content-Type: application/json" \
            -d "$data")
    fi
    
    http_code=$(echo "$response" | tail -n1)
    body=$(echo "$response" | head -n-1)
    
    if [ "$http_code" = "200" ] || [ "$http_code" = "422" ]; then
        echo -e "${GREEN}✓ PASS${NC} (HTTP $http_code)"
        PASSED=$((PASSED + 1))
        return 0
    else
        echo -e "${RED}✗ FAIL${NC} (HTTP $http_code)"
        echo "  Response: $body"
        FAILED=$((FAILED + 1))
        return 1
    fi
}

echo "1. Health Check Endpoints"
echo "-------------------------"
test_endpoint "Root endpoint" "GET" "/"
test_endpoint "Health endpoint" "GET" "/health"
echo ""

echo "2. Configuration Endpoints"
echo "-------------------------"
test_endpoint "Get config" "GET" "/api/config"
test_endpoint "Get session" "GET" "/api/session"
echo ""

echo "3. Model Discovery"
echo "-------------------------"
test_endpoint "Get OpenAI models" "GET" "/api/models/openai"
test_endpoint "Get Ollama models" "GET" "/api/models/ollama"
echo ""

echo "4. Workflow Endpoints (Expected to fail without data)"
echo "-------------------------"
test_endpoint "Scrape job (no data)" "POST" "/api/scrape" '{}'
test_endpoint "Generate CV (no data)" "POST" "/api/generate" '{}'
test_endpoint "Chat refine (no data)" "POST" "/api/chat" '{}'
echo ""

echo "5. Session Management"
echo "-------------------------"
test_endpoint "Reset session" "POST" "/api/reset" '{}'
echo ""

echo "=========================================="
echo "Test Results"
echo "=========================================="
echo -e "${GREEN}Passed: $PASSED${NC}"
echo -e "${RED}Failed: $FAILED${NC}"
echo ""

if [ $FAILED -eq 0 ]; then
    echo -e "${GREEN}✓ All tests passed!${NC}"
    exit 0
else
    echo -e "${YELLOW}⚠ Some tests failed${NC}"
    exit 1
fi
