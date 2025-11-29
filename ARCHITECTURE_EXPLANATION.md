# Architecture Explanation - What We're Using

## Current Setup (After Fixes)

### ✅ Step 1: Gemini Analysis (WORKING)
- **Service**: Google AI Studio / Google AI SDK
- **API**: Direct API with API Key
- **Library**: `google.generativeai` (NOT Vertex AI)
- **Authentication**: API Key from https://aistudio.google.com/app/apikey
- **Status**: ✅ WORKING - Uses your API key directly

**Code Location:**
```python
import google.generativeai as genai
genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel('gemini-2.0-flash')
```

### ❌ Step 2: Image Generation (DISABLED FOR MVP)
- **Service**: Vertex AI (Google Cloud)
- **API**: Vertex AI Imagen
- **Library**: `vertexai.preview.vision_models.ImageGenerationModel`
- **Authentication**: Application Default Credentials (ADC) - requires GCP project permissions
- **Status**: ❌ DISABLED - Permission issues with project `polished-core-415511`

**Why it's disabled:**
- Vertex AI requires specific IAM roles on the GCP project
- The project `polished-core-415511` doesn't have the right permissions
- We switched to project `gen-lang-client-0423779839` but still had issues
- For MVP, we're skipping image generation

## The Two Different Services

### Google AI Studio (What we're using for Gemini)
- **What it is**: Direct API access to Gemini models
- **Authentication**: Simple API key
- **Access**: https://aistudio.google.com/app/apikey
- **Pros**: Easy to use, no complex permissions
- **Cons**: Only for Gemini models, not for image generation

### Vertex AI (What we tried for Imagen)
- **What it is**: Google Cloud Platform service for AI/ML
- **Authentication**: GCP project + IAM roles + Application Default Credentials
- **Access**: Requires GCP project with proper permissions
- **Pros**: Access to Imagen (image generation), more enterprise features
- **Cons**: Complex setup, requires IAM permissions, billing setup

## Why The Confusion?

1. **Both are Google services** but different APIs
2. **Google AI Studio** = Simple API key access (what we use for Gemini)
3. **Vertex AI** = Enterprise GCP service (what we tried for Imagen)

## Current Flow

```
User clicks button
    ↓
Extension sends image to backend
    ↓
Backend uses Google AI SDK (API key) → Gemini analysis ✅
    ↓
Backend returns original image (no generation) ⚠️
    ↓
Extension shows comparison slider (same image both sides)
```

## What We Need for Full Functionality

To enable image generation, we need ONE of these:

### Option 1: Fix Vertex AI Permissions
- Grant proper IAM roles on GCP project
- Enable Vertex AI API
- Set up billing
- Use Imagen for image generation

### Option 2: Use Alternative Image Generation
- Use DALL-E API (OpenAI) - requires OpenAI API key
- Use Stable Diffusion API - various providers
- Use other image generation services

### Option 3: Skip Image Generation (Current MVP)
- Just show the analysis
- Return original image
- Add generation later

## Summary

- **Gemini (Analysis)**: ✅ Using Google AI Studio SDK with API key - WORKING
- **Imagen (Generation)**: ❌ Would use Vertex AI but disabled due to permissions
- **Current State**: Analysis works, generation skipped for MVP

