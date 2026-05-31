# AI CV Builder - Testing Guide

This document provides comprehensive testing instructions for the AI CV Builder, specifically for testing the complete workflow with all supported AI providers.

## Table of Contents

1. [Overview](#overview)
2. [Prerequisites](#prerequisites)
3. [Test Scripts](#test-scripts)
4. [Testing Individual Providers](#testing-individual-providers)
5. [Testing Complete Workflow](#testing-complete-workflow)
6. [Interpreting Results](#interpreting-results)
7. [Troubleshooting](#troubleshooting)

## Overview

The AI CV Builder supports four types of AI providers:

1. **OpenAI** - Cloud-based (GPT-4o, GPT-4o-mini)
2. **Anthropic** - Cloud-based (Claude 3.5 Sonnet, Claude 3 Haiku)
3. **Ollama** - Local models (Llama, Mistral, etc.)
4. **Custom** - OpenAI-compatible endpoints (LM Studio, vLLM, etc.)

This guide covers testing the complete CV generation workflow with each provider to ensure compatibility and proper functionality.

## Prerequisites

### Required

- Python 3.10+ with virtual environment activated
- Backend dependencies installed (`pip install -r backend/requirements.txt`)
- At least ONE AI provider configured (see Configuration section below)

### Optional (for comprehensive testing)

- API keys for OpenAI and/or Anthropic
- Ollama installed with at least one model
- Custom endpoint running (LM Studio, vLLM, etc.)

### Configuration

All configuration is done via the `.env` file in the project root. Copy `.env.example` to `.env` and fill in your credentials:

```bash
cp .env.example .env
# Edit .env with your API keys
```

#### OpenAI Configuration

```env
OPENAI_API_KEY=sk-proj-your-key-here
```

Get your API key from: https://platform.openai.com/api-keys

#### Anthropic Configuration

```env
ANTHROPIC_API_KEY=sk-ant-your-key-here
```

Get your API key from: https://console.anthropic.com/settings/keys

#### Ollama Configuration

No API key needed. Install Ollama and pull a model:

```bash
# Install Ollama from https://ollama.ai
ollama serve  # Start Ollama service
ollama pull llama3.1:8b  # Pull a model
```

#### Custom Endpoint Configuration

```env
CUSTOM_API_BASE_URL=http://localhost:1234/v1
CUSTOM_API_KEY=  # Optional, leave empty if not required
CUSTOM_MODEL_NAME=llama-3.1-8b-instruct  # Optional, will auto-detect
```

## Test Scripts

The project includes two test scripts:

### 1. Simple Provider Test (`test_ai_providers_simple.py`)

**Purpose**: Quick test of all configured AI providers  
**Duration**: 2-5 minutes per provider  
**Use case**: Verify providers are configured correctly and can generate CVs

```bash
python3 backend/test_ai_providers_simple.py
```

**What it tests**:
- Provider availability and configuration
- Model discovery (for Ollama and custom endpoints)
- Basic CV generation with sample data
- LaTeX output validation

### 2. Full Workflow Test (`test_workflow_integration.py`)

**Purpose**: Comprehensive end-to-end workflow testing  
**Duration**: 5-10 minutes per provider  
**Use case**: Full validation including chat refinement

```bash
python3 backend/test_workflow_integration.py
```

**What it tests**:
- Job scraping (mocked)
- Profile parsing
- CV generation
- Chat refinement
- GitHub push (mocked)

**Note**: This script has more dependencies and may require fixing the models.py Pydantic issue first.

## Testing Individual Providers

### Testing OpenAI

1. Set your API key in `.env`:
   ```env
   OPENAI_API_KEY=sk-proj-your-key-here
   ```

2. Run the test:
   ```bash
   python3 backend/test_ai_providers_simple.py
   ```

3. Expected output:
   ```
   ================================================================================
                                    Testing OpenAI                                 
   ================================================================================
   
   ℹ Testing openai/gpt-4o-mini...
   ℹ Generating CV (may take 30-60 seconds)...
   ✓ CV generated successfully (2847 chars)
   ✓ gpt-4o-mini: Success
   
   ℹ Testing openai/gpt-4o...
   ℹ Generating CV (may take 30-60 seconds)...
   ✓ CV generated successfully (3124 chars)
   ✓ gpt-4o: Success
   ```

4. Verify:
   - Both models generate CVs successfully
   - Generated CVs are 500+ characters
   - Output contains valid LaTeX structure

### Testing Anthropic

1. Set your API key in `.env`:
   ```env
   ANTHROPIC_API_KEY=sk-ant-your-key-here
   ```

2. Run the test:
   ```bash
   python3 backend/test_ai_providers_simple.py
   ```

3. Expected output:
   ```
   ================================================================================
                                  Testing Anthropic                                
   ================================================================================
   
   ℹ Testing anthropic/claude-3-haiku-20240307...
   ℹ Generating CV (may take 30-60 seconds)...
   ✓ CV generated successfully (2654 chars)
   ✓ claude-3-haiku-20240307: Success
   
   ℹ Testing anthropic/claude-3-5-sonnet-20241022...
   ℹ Generating CV (may take 30-60 seconds)...
   ✓ CV generated successfully (3421 chars)
   ✓ claude-3-5-sonnet-20241022: Success
   ```

4. Verify:
   - Both models generate CVs successfully
   - Claude 3.5 Sonnet typically produces longer, more detailed CVs
   - Output is valid LaTeX

### Testing Ollama

1. Install and start Ollama:
   ```bash
   # Install from https://ollama.ai
   ollama serve
   ```

2. Pull a model:
   ```bash
   ollama pull llama3.1:8b
   # Or: ollama pull mistral:7b
   ```

3. Run the test:
   ```bash
   python3 backend/test_ai_providers_simple.py
   ```

4. Expected output:
   ```
   ================================================================================
                                   Testing Ollama                                  
   ================================================================================
   
   ℹ Found models: llama3.1:8b, mistral:7b
   ℹ Testing ollama/llama3.1:8b...
   ℹ Generating CV (may take 30-60 seconds)...
   ✓ CV generated successfully (2234 chars)
   ✓ llama3.1:8b: Success
   ```

5. Verify:
   - Ollama service is running
   - Models are discovered automatically
   - CV generation works (may be slower than cloud providers)

**Note**: Local models require good hardware:
- 8B models: 8GB RAM minimum, 16GB recommended
- 70B models: 64GB RAM minimum, GPU highly recommended

### Testing Custom Endpoint

1. Start your custom endpoint (example with LM Studio):
   ```bash
   # Download and install LM Studio from https://lmstudio.ai
   # Load a model and start the server (default port 1234)
   ```

2. Configure in `.env`:
   ```env
   CUSTOM_API_BASE_URL=http://localhost:1234/v1
   CUSTOM_API_KEY=  # Leave empty for LM Studio
   CUSTOM_MODEL_NAME=  # Will auto-detect
   ```

3. Run the test:
   ```bash
   python3 backend/test_ai_providers_simple.py
   ```

4. Expected output:
   ```
   ================================================================================
                               Testing Custom Endpoint                             
   ================================================================================
   
   ℹ Found models: llama-3.1-8b-instruct
   ℹ Testing custom/llama-3.1-8b-instruct...
   ℹ Generating CV (may take 30-60 seconds)...
   ✓ CV generated successfully (2456 chars)
   ✓ llama-3.1-8b-instruct: Success
   ```

5. Verify:
   - Endpoint is accessible
   - Models are discovered (or manually specified)
   - CV generation works

## Testing Complete Workflow

For comprehensive testing of the entire workflow (job scraping → profile parsing → CV generation → chat refinement → GitHub push):

### Using the Full Integration Test

```bash
python3 backend/test_workflow_integration.py --all-providers
```

Or test a specific provider:

```bash
python3 backend/test_workflow_integration.py --provider openai
python3 backend/test_workflow_integration.py --provider anthropic
python3 backend/test_workflow_integration.py --provider ollama
python3 backend/test_workflow_integration.py --provider custom
```

### Manual End-to-End Testing

For the most thorough testing, use the actual application:

1. **Start the backend**:
   ```bash
   cd backend
   source venv/bin/activate  # or venv\Scripts\activate on Windows
   uvicorn app.main:app --reload
   ```

2. **Start the frontend**:
   ```bash
   cd frontend
   npm run dev
   ```

3. **Test workflow**:
   - Open http://localhost:5173 in your browser
   - Enter a job URL (or use test data)
   - Upload profile files
   - Select AI provider and model
   - Generate CV
   - Review generated CV
   - Test chat refinement
   - Test GitHub push (requires GitHub configuration)

4. **Verify each step**:
   - Job description is scraped correctly
   - Profile is parsed and sections detected
   - CV is generated in LaTeX format
   - CV is tailored to the job description
   - Chat refinement works
   - GitHub push succeeds (if configured)

## Interpreting Results

### Success Indicators

✓ **Provider configured correctly**:
- API key is valid
- Service is accessible
- Models are discovered

✓ **CV generation successful**:
- Generated CV is 500+ characters
- Contains valid LaTeX structure (`\documentclass`, `\begin{document}`, `\end{document}`)
- Content is tailored to job description
- Includes relevant information from user profile

✓ **Chat refinement working**:
- AI responds to refinement requests
- Proposed changes are relevant
- Updated CV maintains LaTeX validity

### Failure Indicators

✗ **Provider not configured**:
- API key missing or invalid
- Service not running (Ollama, custom endpoint)
- Network connectivity issues

✗ **CV generation failed**:
- Timeout (>120 seconds)
- Invalid API response
- Generated content too short
- Missing LaTeX structure

✗ **Quality issues**:
- CV not tailored to job description
- Missing key information from profile
- LaTeX syntax errors
- Content exceeds 2 pages

## Troubleshooting

### OpenAI Issues

**"Invalid API key"**:
- Verify key starts with `sk-` or `sk-proj-`
- Check for spaces or newlines in `.env`
- Regenerate key at https://platform.openai.com/api-keys

**"Insufficient quota"**:
- Add payment method at https://platform.openai.com/account/billing
- Check usage limits
- Try GPT-4o-mini (cheaper)

**"Rate limit exceeded"**:
- Wait 60 seconds and retry
- Upgrade your plan
- Use different API key

### Anthropic Issues

**"Invalid API key"**:
- Verify key starts with `sk-ant-`
- Check for spaces in `.env`
- Regenerate key at https://console.anthropic.com/settings/keys

**"Rate limit exceeded"**:
- Free tier: 5 requests/minute limit
- Wait 60 seconds
- Upgrade to paid tier

**"Overloaded"**:
- Anthropic servers are busy
- Wait 30-60 seconds and retry
- Try different model (Haiku is faster)

### Ollama Issues

**"Cannot connect to Ollama"**:
- Start Ollama: `ollama serve`
- Check if running: `curl http://localhost:11434/api/tags`
- Check firewall settings

**"No models found"**:
- Pull a model: `ollama pull llama3.1:8b`
- List models: `ollama list`
- Verify Ollama is running

**"Out of memory"**:
- Use smaller model (8B instead of 70B)
- Close other applications
- Add more RAM
- Use GPU acceleration if available

**Slow generation**:
- Normal for local models
- Use smaller models
- Enable GPU acceleration
- Upgrade hardware

### Custom Endpoint Issues

**"Cannot connect"**:
- Verify endpoint is running
- Check base URL format (should end with `/v1`)
- Test manually: `curl http://localhost:1234/v1/models`
- Check firewall settings

**"Model not found"**:
- Set `CUSTOM_MODEL_NAME` manually in `.env`
- Check available models at endpoint
- Verify model is loaded in server

**"Invalid response format"**:
- Ensure endpoint implements OpenAI API format
- Check server logs for errors
- Try different endpoint software

### General Issues

**"Timeout"**:
- Increase timeout in code (default 120s)
- Check internet connection (cloud providers)
- Check hardware (local models)
- Try different model

**"LaTeX validation failed"**:
- AI generated invalid LaTeX
- Try different model
- Check prompt engineering
- Report issue with example

**"CV quality poor"**:
- Try different model (GPT-4o, Claude 3.5 Sonnet for best quality)
- Improve user profile content
- Provide more detailed job description
- Adjust system prompt

## Test Results Documentation

After running tests, document your results:

### Example Test Report

```
Test Date: 2024-01-15
Tester: [Your Name]
Environment: Ubuntu 22.04, Python 3.10

Provider Test Results:

1. OpenAI
   - gpt-4o-mini: ✓ PASS (2.3s, 2847 chars)
   - gpt-4o: ✓ PASS (4.1s, 3124 chars)
   - Quality: Excellent, well-tailored
   - ATS Compatibility: ✓ Verified

2. Anthropic
   - claude-3-haiku: ✓ PASS (1.8s, 2654 chars)
   - claude-3.5-sonnet: ✓ PASS (3.7s, 3421 chars)
   - Quality: Excellent, detailed
   - ATS Compatibility: ✓ Verified

3. Ollama
   - llama3.1:8b: ✓ PASS (12.4s, 2234 chars)
   - Quality: Good, slightly less polished
   - ATS Compatibility: ✓ Verified

4. Custom (LM Studio)
   - llama-3.1-8b-instruct: ✓ PASS (15.2s, 2456 chars)
   - Quality: Good
   - ATS Compatibility: ✓ Verified

Overall: 8/8 models passed (100%)
Recommendation: All providers working correctly
```

## Continuous Testing

For ongoing development:

1. **Run tests before commits**:
   ```bash
   python3 backend/test_ai_providers_simple.py
   ```

2. **Test after configuration changes**:
   - After updating `.env`
   - After changing AI provider settings
   - After updating prompts

3. **Test after code changes**:
   - After modifying chain implementations
   - After updating models
   - After changing LaTeX template

4. **Periodic full testing**:
   - Weekly: Test all providers
   - Monthly: Full end-to-end workflow test
   - Before releases: Comprehensive testing

## Additional Resources

- **OpenAI Documentation**: https://platform.openai.com/docs
- **Anthropic Documentation**: https://docs.anthropic.com
- **Ollama Documentation**: https://ollama.ai/docs
- **LangChain Documentation**: https://python.langchain.com/docs
- **Project README**: See `README.md` for setup instructions
- **Configuration Guide**: See `.env.example` for detailed configuration

## Support

If you encounter issues not covered in this guide:

1. Check the main `TROUBLESHOOTING.md` file
2. Review `.env.example` for configuration examples
3. Check provider status pages:
   - OpenAI: https://status.openai.com
   - Anthropic: https://status.anthropic.com
4. Review LangChain documentation for provider-specific issues
5. Check project issues on GitHub

## Conclusion

This testing guide ensures that the AI CV Builder works correctly with all supported AI providers. Regular testing helps maintain quality and catch issues early.

For questions or issues, refer to the project documentation or create an issue in the repository.
