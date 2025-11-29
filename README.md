# ThisWomanDoesNotExist - Local Testing Guide

## Prerequisites

1. **Python 3.8+** (you have Python 3.11.6 ✓)
2. **Google Cloud Project** with Vertex AI API enabled
3. **Chrome Browser** (for testing the extension)
4. **Google Cloud credentials** set up (service account key or `gcloud auth application-default login`)

## Step 1: Set Up Backend

### 1.1 Install Python Dependencies

```bash
cd backend
pip install -r requirements.txt
```

Or if you prefer a virtual environment:

```bash
cd backend
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 1.2 Configure Google Cloud Project

Edit `backend/main.py` and update line 25:

```python
PROJECT_ID = "your-actual-project-id"  # Replace with your GCP project ID
```

### 1.3 Set Up Google Cloud Authentication

Option A - Using Service Account (Recommended for production):
```bash
export GOOGLE_APPLICATION_CREDENTIALS="/path/to/your/service-account-key.json"
```

Option B - Using gcloud CLI (Good for local testing):
```bash
gcloud auth application-default login
```

### 1.4 Start the Backend Server

```bash
cd backend
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

The server will start at `http://localhost:8000`

You can test it by visiting:
- Health check: http://localhost:8000/health
- API docs: http://localhost:8000/docs

## Step 2: Set Up Chrome Extension

### 2.1 Load the Extension

1. Open Chrome and navigate to `chrome://extensions/`
2. Enable **Developer mode** (toggle in top-right corner)
3. Click **"Load unpacked"**
4. Select the `extension/` folder from this project
5. The extension should now appear in your extensions list

### 2.2 Verify Extension is Active

- You should see "Reality Check" in your extensions list
- The extension icon will appear in your browser toolbar (if you add icons later)

## Step 3: Test the Extension

### 3.1 Test on a Webpage

1. Navigate to any webpage with images of women (e.g., Instagram, fashion websites, etc.)
2. Wait a few seconds for the extension to scan the page
3. If faces are detected, you'll see a **"✨ Reality Check"** button appear on the top-right of images with detected faces
4. Click the button
5. You'll see "⏳ Scanning..." while it processes
6. Once complete, the image will be replaced with a **Before/After comparison slider**
7. Drag the slider handle left/right to compare the original vs. unfiltered version

### 3.2 Troubleshooting

**Backend not responding:**
- Check that the backend server is running on port 8000
- Check browser console (F12) for CORS errors
- Verify `BACKEND_URL` in `extension/content.js` matches your backend URL

**No buttons appearing:**
- Open browser DevTools (F12) → Console tab
- Look for errors from MediaPipe or face detection
- Some images may not have detectable faces

**Google Cloud errors:**
- Verify your PROJECT_ID is correct
- Ensure Vertex AI API is enabled in your GCP project
- Check that you have proper authentication set up
- Verify you have billing enabled (Vertex AI requires billing)

**Face detection not working:**
- MediaPipe loads from CDN, so you need internet connection
- Some images may be too small or low quality
- Check browser console for MediaPipe loading errors

## Step 4: Development Tips

### Backend Development

- The server runs with `--reload` so it auto-restarts on code changes
- Check logs in the terminal for API errors
- Use `/docs` endpoint to test the API directly

### Extension Development

- After making changes to `content.js` or `styles.css`:
  1. Go to `chrome://extensions/`
  2. Click the refresh icon on the Reality Check extension
  3. Reload the webpage you're testing on

### Testing the API Directly

You can test the `/unfilter` endpoint using curl or the Swagger UI at `http://localhost:8000/docs`:

```bash
curl -X POST "http://localhost:8000/unfilter" \
  -H "Content-Type: application/json" \
  -d '{
    "image_base64": "base64-encoded-image-string-here"
  }'
```

## Common Issues

1. **CORS errors**: Backend already has CORS middleware configured for all origins
2. **Port 8000 in use**: Change port in `uvicorn` command and update `BACKEND_URL` in `content.js`
3. **MediaPipe not loading**: Check internet connection and CDN availability
4. **Vertex AI quota exceeded**: Check your GCP billing and quotas

## Next Steps

- Add extension icons to `extension/icons/` folder (16px, 48px, 128px PNGs)
- Customize the styling in `styles.css`
- Adjust face detection sensitivity in `content.js`
- Add more error handling and user feedback


