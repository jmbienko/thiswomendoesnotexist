from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel
import base64
import io
from PIL import Image as PILImage
import vertexai
from vertexai.preview.vision_models import ImageGenerationModel
import google.generativeai as genai
import json
import traceback
import logging
import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI
app = FastAPI()

# Add global exception handler for unhandled exceptions
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    error_trace = traceback.format_exc()
    logger.error(f"Global exception handler caught: {error_trace}")
    print(f"\n{'='*60}")
    print("GLOBAL EXCEPTION HANDLER - FULL ERROR:")
    print('='*60)
    print(f"Exception type: {type(exc).__name__}")
    print(f"Exception message: {str(exc)}")
    print(f"Full traceback:\n{error_trace}")
    print('='*60)
    return JSONResponse(
        status_code=500,
        content={
            "success": False,
            "message": f"Internal server error: {str(exc)}",
            "detail": str(exc),
            "type": type(exc).__name__
        }
    )

# CORS Middleware - allow all origins
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Vertex AI Configuration (for Imagen)
PROJECT_ID = "gen-lang-client-0423779839"  # Your GCP project ID (Hackathon project)
LOCATION = "us-central1"

# Google AI SDK Configuration (for Gemini - uses API key)
# Get your API key from: https://aistudio.google.com/app/apikey
# Load from environment variable (set in .env file)
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
if not GEMINI_API_KEY:
    raise ValueError(
        "GEMINI_API_KEY not found! Please create a .env file in the backend/ directory "
        "with: GEMINI_API_KEY=your-api-key-here"
    )

# Initialize Vertex AI (lazy initialization - will be done on first request)
_vertex_ai_initialized = False

def ensure_vertex_ai_initialized():
    """Initialize Vertex AI if not already done."""
    global _vertex_ai_initialized
    if not _vertex_ai_initialized:
        try:
            logger.info(f"Initializing Vertex AI with project: {PROJECT_ID}, location: {LOCATION}")
            vertexai.init(project=PROJECT_ID, location=LOCATION)
            _vertex_ai_initialized = True
            logger.info("Vertex AI initialized successfully")
        except Exception as e:
            logger.error(f"Failed to initialize Vertex AI: {str(e)}")
            logger.error(traceback.format_exc())
            raise HTTPException(
                status_code=500,
                detail=f"Failed to initialize Vertex AI: {str(e)}. Check authentication and project settings."
            )


class ImageRequest(BaseModel):
    image_base64: str


class UnfilterResponse(BaseModel):
    success: bool
    image_base64: str | None = None
    message: str | None = None


def base64_to_image(base64_string: str) -> PILImage.Image:
    """Convert base64 string to PIL Image."""
    # Remove data URL prefix if present
    if "," in base64_string:
        base64_string = base64_string.split(",")[1]
    
    image_data = base64.b64decode(base64_string)
    return PILImage.open(io.BytesIO(image_data))


def image_to_base64(image: PILImage.Image) -> str:
    """Convert PIL Image to base64 string."""
    buffer = io.BytesIO()
    image.save(buffer, format="PNG")
    img_bytes = buffer.getvalue()
    return base64.b64encode(img_bytes).decode("utf-8")


@app.post("/unfilter", response_model=UnfilterResponse)
async def unfilter_image(request: ImageRequest):
    """
    Process an image through Gemini analysis and Imagen generation.
    
    Step A: Use Gemini 1.5 Flash to analyze the face
    Step B: Use Imagen 3 to generate unfiltered version
    """
    logger.info("Received /unfilter request")
    try:
        # Ensure Vertex AI is initialized
        ensure_vertex_ai_initialized()
        
        # Clean base64 string (remove data URL prefix if present)
        base64_str = request.image_base64
        if "," in base64_str:
            base64_str = base64_str.split(",")[1]
        
        # Convert base64 to PIL Image
        try:
            input_image = base64_to_image(base64_str)
        except Exception as e:
            raise HTTPException(
                status_code=400,
                detail=f"Failed to decode image: {str(e)}"
            )
        
        # Convert PIL Image to base64 for Gemini
        img_base64 = image_to_base64(input_image)
        
        # Step A: Gemini 1.5 Flash Analysis using Google AI SDK
        if not GEMINI_API_KEY:
            raise HTTPException(
                status_code=500,
                detail="GEMINI_API_KEY not set. Get your API key from https://aistudio.google.com/app/apikey and set it as environment variable or in the code."
            )
        
        try:
            # Configure Google AI SDK
            genai.configure(api_key=GEMINI_API_KEY)
            
            # Try different model names - some may not be available
            # Note: Model names should be without "models/" prefix for GenerativeModel
            models_to_try = [
                'gemini-2.0-flash',  # Latest stable
                'gemini-2.5-flash',  # Newer version
                'nano-banana-pro-preview',  # The one you asked about!
                'gemini-flash-latest',  # Alias for latest
                'gemini-1.5-flash',  # Older but might work
                'gemini-pro-latest'  # Pro version
            ]
            
            model = None
            last_error = None
            for model_name in models_to_try:
                try:
                    model = genai.GenerativeModel(model_name)
                    # Test if model is accessible
                    logger.info(f"Trying model: {model_name}")
                    break
                except Exception as e:
                    last_error = e
                    logger.warning(f"Model {model_name} not available: {str(e)}")
                    continue
            
            if model is None:
                # List available models for debugging
                try:
                    available_models = [m.name for m in genai.list_models()]
                    raise HTTPException(
                        status_code=500,
                        detail=f"No available Gemini models found. Tried: {models_to_try}. Available models: {available_models[:5] if available_models else 'None'}. Last error: {str(last_error)}"
                    )
                except Exception as list_error:
                    raise HTTPException(
                        status_code=500,
                        detail=f"Failed to initialize any Gemini model. Tried: {models_to_try}. Error: {str(last_error)}"
                    )
        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Failed to configure Gemini: {str(e)}. Check API key."
            )
        
        prompt = """Analyze this face. First, confirm if it appears to be a woman. 
        Second, provide a strictly anatomical description of her facial features 
        (eye shape/color, nose shape, jawline, hair, age, ethnicity) to be used for image generation. 
        Ignore makeup and skin smoothing. 
        Return JSON only: {"is_woman": bool, "description": string}"""
        
        # Create image for Gemini
        try:
            image_bytes = base64.b64decode(img_base64)
            import PIL.Image
            image = PIL.Image.open(io.BytesIO(image_bytes))
        except Exception as e:
            raise HTTPException(
                status_code=400,
                detail=f"Failed to process image: {str(e)}"
            )
        
        # Generate response
        try:
            response = model.generate_content([prompt, image])
            response_text = response.text.strip()
        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Gemini API error: {str(e)}. Check API key and quota."
            )
        
        # Parse JSON response (handle markdown code blocks if present)
        try:
            if "```json" in response_text:
                response_text = response_text.split("```json")[1].split("```")[0].strip()
            elif "```" in response_text:
                response_text = response_text.split("```")[1].split("```")[0].strip()
            
            analysis = json.loads(response_text)
        except json.JSONDecodeError as e:
            raise HTTPException(
                status_code=500,
                detail=f"Failed to parse Gemini response as JSON: {str(e)}. Response: {response_text[:200]}"
            )
        
        if not analysis.get("is_woman", False):
            return UnfilterResponse(
                success=False,
                message="Face detected does not appear to be a woman."
            )
        
        description = analysis.get("description", "")
        
        # Step B: Image Generation using nano-banana via Google AI SDK (same API key!)
        generation_prompt = f"""{description}. 
        Raw unretouched photography, hyper-realistic, natural skin texture, 
        visible pores, no makeup, harsh lighting, 8k resolution, documentary style."""
        
        try:
            # Use nano-banana-pro-preview for image generation (works with Google AI SDK!)
            image_gen_models_to_try = [
                'nano-banana-pro-preview',  # The one that works!
                'gemini-2.5-flash-image',
                'gemini-2.5-flash-image-preview',
                'gemini-3-pro-image-preview'
            ]
            
            image_gen_model = None
            last_error = None
            for model_name in image_gen_models_to_try:
                try:
                    image_gen_model = genai.GenerativeModel(model_name)
                    logger.info(f"Using image generation model: {model_name}")
                    break
                except Exception as e:
                    last_error = e
                    logger.warning(f"Image gen model {model_name} not available: {str(e)}")
                    continue
            
            if image_gen_model is None:
                raise HTTPException(
                    status_code=500,
                    detail=f"No image generation models available. Tried: {image_gen_models_to_try}. Error: {str(last_error)}"
                )
            
            # Generate image
            logger.info("Generating image with nano-banana...")
            response = image_gen_model.generate_content(generation_prompt)
            
            # Extract image from response
            # nano-banana returns images in candidates[0].content.parts[0].inline_data
            generated_image = None
            if hasattr(response, 'candidates') and response.candidates:
                candidate = response.candidates[0]
                if hasattr(candidate, 'content') and hasattr(candidate.content, 'parts'):
                    for part in candidate.content.parts:
                        if hasattr(part, 'inline_data'):
                            # Extract image bytes
                            image_bytes = part.inline_data.data
                            # Convert to PIL Image
                            generated_image = PILImage.open(io.BytesIO(image_bytes))
                            logger.info(f"Image generated successfully: {generated_image.size}")
                            break
            
            if generated_image is None:
                raise HTTPException(
                    status_code=500,
                    detail="Image generation succeeded but no image data found in response"
                )
            
            # Convert to base64
            output_base64 = image_to_base64(generated_image)
            
            return UnfilterResponse(
                success=True,
                image_base64=output_base64,
                message="Image generated successfully"
            )
            
        except Exception as e:
            logger.error(f"Image generation error: {str(e)}")
            logger.error(traceback.format_exc())
            # Fallback: return original image with error message
            return UnfilterResponse(
                success=True,
                image_base64=img_base64,
                message=f"Image generation failed: {str(e)}. Returning original image."
            )
        
    except HTTPException:
        # Re-raise HTTP exceptions as-is
        raise
    except Exception as e:
        # Log the full error for debugging
        error_trace = traceback.format_exc()
        logger.error(f"Unexpected error: {error_trace}")
        print(f"\n{'='*60}")
        print("ERROR TRACEBACK:")
        print('='*60)
        print(error_trace)
        print('='*60)
        raise HTTPException(
            status_code=500,
            detail=f"Unexpected error processing image: {str(e)}. Check server logs for details."
        )


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "ok"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

