# Architecture Overview - "This Women Does Not Exist"

## High-Level Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Chrome Browser                            │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  Extension (Content Script)                          │   │
│  │  - Scans webpages for images                         │   │
│  │  - Detects faces using browser FaceDetector API      │   │
│  │  - Shows "This Women Does Not Exist" button         │   │
│  │  - Handles user interaction                         │   │
│  └──────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
                          │
                          │ HTTP POST
                          │ (image as base64)
                          ▼
┌─────────────────────────────────────────────────────────────┐
│              Backend Server (FastAPI)                        │
│              http://localhost:8000                            │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  POST /unfilter                                     │   │
│  │  1. Receives base64 image                           │   │
│  │  2. Calls Gemini (Google AI SDK) for analysis       │   │
│  │  3. Calls nano-banana (Google AI SDK) for generation│   │
│  │  4. Returns generated image as base64               │   │
│  └──────────────────────────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
                          │
                          │ API Calls
                          ▼
┌─────────────────────────────────────────────────────────────┐
│              Google AI Studio (API Key)                       │
│  ┌──────────────────┐         ┌──────────────────┐          │
│  │  Gemini 2.0      │         │  nano-banana     │          │
│  │  Flash           │         │  pro-preview    │          │
│  │  (Analysis)      │         │  (Generation)    │          │
│  └──────────────────┘         └──────────────────┘          │
└─────────────────────────────────────────────────────────────┘
```

## Component Breakdown

### 1. Chrome Extension (Frontend)

**Location:** `/extension/`

**Files:**
- `manifest.json` - Extension configuration (Manifest V3)
- `content.js` - Main logic that runs on webpages
- `styles.css` - Button and slider styling
- `background.js` - Service worker (minimal, handles lifecycle)

**How it works:**
1. **Content Script Injection**: Automatically injected into all webpages
2. **Image Scanning**: Scans page for `<img>` tags
3. **Face Detection**: Uses browser's native `FaceDetector` API
4. **Button Overlay**: Adds "✨ This Women Does Not Exist" button on detected faces
5. **User Interaction**: 
   - User clicks button
   - Image is converted to base64
   - Sent to backend via `fetch()`
   - Receives generated image
   - Shows before/after comparison slider

**Key Functions:**
- `detectFace()` - Detects if image contains a face
- `imageToBase64()` - Converts image to base64 (handles CORS)
- `sendToBackend()` - Sends image to backend API
- `createComparisonSlider()` - Creates before/after slider UI
- `processRealityCheck()` - Main processing function

### 2. Backend Server (FastAPI)

**Location:** `/backend/`

**Files:**
- `main.py` - FastAPI server with all logic
- `requirements.txt` - Python dependencies

**API Endpoint:**
- `POST /unfilter` - Main endpoint for processing images
- `GET /health` - Health check

**Processing Flow:**
```
1. Receive Request
   └─> Image as base64 string
   
2. Step A: Gemini Analysis
   └─> Use Google AI SDK (API key)
   └─> Model: gemini-2.0-flash
   └─> Prompt: "Analyze face, is it a woman? Describe features..."
   └─> Returns: {"is_woman": bool, "description": string}
   
3. Step B: Image Generation
   └─> Use Google AI SDK (same API key)
   └─> Model: nano-banana-pro-preview
   └─> Prompt: "{description}. Raw unretouched photography..."
   └─> Returns: Generated image
   
4. Return Response
   └─> Generated image as base64
```

**Key Functions:**
- `unfilter_image()` - Main endpoint handler
- `base64_to_image()` - Converts base64 to PIL Image
- `image_to_base64()` - Converts PIL Image to base64
- `ensure_vertex_ai_initialized()` - (Not used anymore, legacy)

### 3. Google AI Studio (External Service)

**Authentication:** API Key (stored in `GEMINI_API_KEY`)

**Services Used:**
1. **Gemini 2.0 Flash** - For face analysis
   - Input: Image + text prompt
   - Output: JSON with analysis
   
2. **nano-banana-pro-preview** - For image generation
   - Input: Text description
   - Output: Generated image (JPEG)

**Why Google AI Studio?**
- Simple API key authentication (no complex GCP setup)
- Both Gemini and image generation in one place
- No Vertex AI permissions needed

## Data Flow

### Complete User Journey

```
1. User visits webpage with images
   │
2. Extension content.js loads
   │
3. Extension scans for <img> tags
   │
4. For each image:
   │  ├─> Check if face detected (FaceDetector API)
   │  └─> If yes: Add "This Women Does Not Exist" button
   │
5. User clicks button
   │
6. Extension:
   │  ├─> Converts image to base64 (handles CORS)
   │  ├─> Shows "⏳ Scanning..." loading state
   │  └─> Sends POST to http://localhost:8000/unfilter
   │
7. Backend receives request
   │
8. Backend Step A: Gemini Analysis
   │  ├─> Decodes base64 to image
   │  ├─> Calls Gemini API with image + prompt
   │  └─> Gets: {"is_woman": true, "description": "..."}
   │
9. Backend Step B: Image Generation
   │  ├─> If is_woman == true:
   │  ├─> Calls nano-banana API with description
   │  └─> Gets: Generated image
   │
10. Backend returns:
    └─> {"success": true, "image_base64": "..."}
    
11. Extension receives response
    │
12. Extension:
    ├─> Creates before/after comparison slider
    ├─> Original image (left/background)
    ├─> Generated image (right/overlay)
    └─> User can drag slider to compare
```

## Technology Stack

### Frontend (Extension)
- **Language:** Vanilla JavaScript (ES6+)
- **APIs:** 
  - Chrome Extension APIs (Manifest V3)
  - Browser FaceDetector API
  - Fetch API (for backend communication)
- **Styling:** CSS3 (gradients, animations)

### Backend
- **Framework:** FastAPI (Python)
- **Server:** Uvicorn (ASGI server)
- **Image Processing:** Pillow (PIL)
- **AI Services:** 
  - `google-generativeai` SDK (for Gemini & nano-banana)
- **CORS:** Enabled for all origins (for extension access)

### External Services
- **Google AI Studio:** 
  - Gemini 2.0 Flash (analysis)
  - nano-banana-pro-preview (image generation)
  - Authentication: API Key

## Key Design Decisions

1. **Why Content Script?**
   - Needs to interact with webpage DOM
   - Must inject buttons into existing images
   - Runs in page context

2. **Why Base64?**
   - Simple way to send images over HTTP
   - No file uploads needed
   - Works with CORS restrictions

3. **Why Google AI Studio (not Vertex AI)?**
   - Simpler authentication (API key vs IAM roles)
   - Both services in one place
   - No GCP project permissions needed
   - Faster setup for MVP

4. **Why nano-banana (not Imagen)?**
   - Available through Google AI SDK
   - Works with same API key
   - No Vertex AI required

5. **Why FastAPI?**
   - Modern async Python framework
   - Built-in CORS support
   - Easy to test and debug
   - Good for MVP development

## Security Considerations

- **API Key:** Currently hardcoded (should use env var in production)
- **CORS:** Open to all origins (should restrict in production)
- **Image Size:** No size limits (should add in production)
- **Rate Limiting:** None (should add in production)

## Current Limitations

1. **Face Detection:** Uses browser API (may not detect all faces)
2. **Image Generation:** May not perfectly match original
3. **No Caching:** Regenerates on every request
4. **No Error Recovery:** Falls back to original image on error
5. **Single Image:** Only processes one image at a time

## Future Improvements

- Add image caching
- Improve face detection accuracy
- Add batch processing
- Better error handling
- Rate limiting
- API key from environment variable
- Support for video frames

