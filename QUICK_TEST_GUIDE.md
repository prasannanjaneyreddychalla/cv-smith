# Quick Test Guide - AI CV Builder

## TL;DR - Run Tests Now

```bash
# Quick test (recommended)
python3 backend/test_ai_providers_simple.py

# Full test (all providers)
python3 backend/test_workflow_integration.py --all-providers

# Test specific provider
python3 backend/test_workflow_integration.py --provider openai
```

## Before Testing

### 1. Configure at least ONE provider in `.env`:

**Option A: OpenAI (easiest, requires API key)**
```env
OPENAI_API_KEY=sk-proj-your-key-here
```
Get key: https://platform.openai.com/api-keys

**Option B: Anthropic (requires API key)**
```env
ANTHROPIC_API_KEY=sk-ant-your-key-here
```
Get key: https://console.anthropic.com/settings/keys

**Option C: Ollama (free, local, no API key)**
```bash
# Install from https://ollama.ai
ollama serve
ollama pull llama3.1:8b
```

**Option D: Custom Endpoint (LM Studio, etc.)**
```env
CUSTOM_API_BASE_URL=http://localhost:1234/v1
```

### 2. Activate virtual environment

```bash
cd backend
source venv/bin/activate  # Linux/Mac
# or
venv\Scripts\activate  # Windows
```

## What to Expect

### ✓ Success Output
```
================================================================================
                                 Testing OpenAI                                 
================================================================================

ℹ Testing openai/gpt-4o-mini...
ℹ Generating CV (may take 30-60 seconds)...
✓ CV generated successfully (2847 chars)
✓ gpt-4o-mini: Success
```

### ⚠ Not Configured
```
⚠ OPENAI_API_KEY not set - skipping
```
**Solution**: Add API key to `.env`

### ✗ Failure
```
✗ gpt-4o-mini: Error: Invalid API key
```
**Solution**: Check API key in `.env`, verify it's correct

## Common Issues

| Issue | Solution |
|-------|----------|
| "No providers configured" | Add at least one API key to `.env` |
| "Invalid API key" | Check key format, regenerate if needed |
| "Cannot connect to Ollama" | Run `ollama serve` |
| "Timeout" | Normal for first run, retry |
| "Rate limit exceeded" | Wait 60 seconds, retry |

## Test Results Interpretation

- **0 tested, 0 passed**: No providers configured → Add API keys
- **2 tested, 2 passed**: ✓ All working perfectly
- **2 tested, 1 passed**: ⚠ One model failed → Check error message
- **2 tested, 0 passed**: ✗ Provider issue → Check configuration

## Next Steps After Testing

1. ✓ **All tests pass**: Ready to use! Start the app:
   ```bash
   # Terminal 1 - Backend
   cd backend && uvicorn app.main:app --reload
   
   # Terminal 2 - Frontend
   cd frontend && npm run dev
   ```

2. ⚠ **Some tests fail**: Check `TESTING.md` for troubleshooting

3. ✗ **All tests fail**: Review configuration in `.env`

## Full Documentation

- **Detailed testing guide**: `TESTING.md`
- **Configuration examples**: `.env.example`
- **Troubleshooting**: `TROUBLESHOOTING.md`
- **Task completion report**: `TASK_18.1_COMPLETION_REPORT.md`

## Quick Commands Reference

```bash
# Test all providers
python3 backend/test_ai_providers_simple.py

# Test specific provider
python3 backend/test_workflow_integration.py --provider openai
python3 backend/test_workflow_integration.py --provider anthropic
python3 backend/test_workflow_integration.py --provider ollama
python3 backend/test_workflow_integration.py --provider custom

# Check Ollama status
curl http://localhost:11434/api/tags

# List Ollama models
ollama list

# Pull Ollama model
ollama pull llama3.1:8b

# Start backend
cd backend && uvicorn app.main:app --reload

# Start frontend
cd frontend && npm run dev
```

## Cost Estimates (Cloud Providers)

- **OpenAI GPT-4o-mini**: ~$0.01 per CV
- **OpenAI GPT-4o**: ~$0.05 per CV
- **Anthropic Claude 3 Haiku**: ~$0.01 per CV
- **Anthropic Claude 3.5 Sonnet**: ~$0.05 per CV
- **Ollama**: FREE (local)
- **Custom**: FREE (local) or varies

## Support

Need help?
1. Check `TESTING.md` for detailed instructions
2. Review error messages in test output
3. Check provider status pages:
   - OpenAI: https://status.openai.com
   - Anthropic: https://status.anthropic.com

---

**Ready to test?** Run: `python3 backend/test_ai_providers_simple.py`
