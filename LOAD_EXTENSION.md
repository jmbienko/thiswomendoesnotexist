# How to Load and Test the Chrome Extension

## Step 1: Load the Extension in Chrome

1. **Open Chrome Extensions Page**
   - Open Google Chrome
   - Navigate to: `chrome://extensions/`
   - Or: Menu (⋮) → Extensions → Manage Extensions

2. **Enable Developer Mode**
   - Toggle the **"Developer mode"** switch in the top-right corner
   - It should turn blue/on

3. **Load the Extension**
   - Click the **"Load unpacked"** button (top-left)
   - Navigate to your project folder: `/Users/joanna/PERSONAL_PROJECTS/WomenPlugin/extension`
   - Select the `extension` folder and click "Select" or "Open"

4. **Verify Extension is Loaded**
   - You should see "Reality Check" appear in your extensions list
   - It should show as "Enabled"
   - If there are any errors, they'll appear in red text

## Step 2: Test the Extension

### Prerequisites
- Make sure your backend server is running on `http://localhost:8000`
- Test the backend health: http://localhost:8000/health

### Testing Steps

1. **Open a Test Webpage**
   - Go to any website with images of women (e.g., Instagram, fashion blogs, news sites)
   - Examples:
     - Instagram profile pages
     - Fashion websites (Vogue, Elle, etc.)
     - News articles with photos
     - Social media feeds

2. **Wait for Face Detection**
   - The extension automatically scans the page for images
   - Wait 2-3 seconds after the page loads
   - Look for images with detected faces

3. **Look for the "Reality Check" Button**
   - On images where faces are detected, you'll see a **"✨ Reality Check"** button
   - The button appears in the top-right corner of the image
   - It has a purple gradient background

4. **Click the Button**
   - Click the "✨ Reality Check" button
   - You'll see it change to "⏳ Scanning..." while processing
   - This sends the image to your backend for AI processing

5. **View the Result**
   - After processing (may take 10-30 seconds), the image will be replaced
   - You'll see a **Before/After comparison slider**
   - **Drag the slider handle** left and right to compare:
     - Left side: Original image
     - Right side: AI-generated unfiltered version

## Step 3: Troubleshooting

### No Buttons Appearing?

1. **Check Browser Console**
   - Press `F12` or `Cmd+Option+I` (Mac) to open DevTools
   - Go to the "Console" tab
   - Look for any red error messages
   - Common issues:
     - MediaPipe not loading (check internet connection)
     - CORS errors (backend not running or wrong URL)
     - Face detection errors

2. **Check Extension Status**
   - Go to `chrome://extensions/`
   - Make sure "Reality Check" is enabled
   - Click "Errors" if any are shown

3. **Verify Backend is Running**
   - Check terminal where you ran `uvicorn`
   - Visit http://localhost:8000/health in your browser
   - Should return: `{"status":"ok"}`

### Button Appears But Clicking Does Nothing?

1. **Check Backend Connection**
   - Open browser DevTools (F12) → Network tab
   - Click the Reality Check button
   - Look for a request to `http://localhost:8000/unfilter`
   - Check if it's successful (200) or has errors

2. **Check Backend Logs**
   - Look at your terminal where uvicorn is running
   - You should see POST requests to `/unfilter`
   - Check for any error messages

### "Error" Message on Button?

1. **Check Backend Logs**
   - The backend might be returning an error
   - Common issues:
     - Google Cloud authentication failed
     - Vertex AI API not enabled
     - Billing not enabled
     - Invalid image format

2. **Check Browser Console**
   - Open DevTools → Console
   - Look for error messages from the extension

### MediaPipe Not Loading?

- The extension loads MediaPipe from a CDN
- You need an internet connection
- If blocked, you may need to allow the CDN in your network settings

## Step 4: Development Tips

### After Making Code Changes

1. **Reload the Extension**
   - Go to `chrome://extensions/`
   - Find "Reality Check"
   - Click the refresh/reload icon (🔄)
   - Reload the webpage you're testing on

2. **View Extension Logs**
   - Go to `chrome://extensions/`
   - Click "service worker" link (if available) for background.js logs
   - Use browser DevTools Console for content.js logs

### Testing Different Websites

- Try different websites to see how it works
- Some sites may have images that are harder to detect
- Some images may be too small or low quality

## Quick Test Checklist

- [ ] Backend server running on port 8000
- [ ] Extension loaded in Chrome
- [ ] Developer mode enabled
- [ ] Visited a webpage with images
- [ ] Waited a few seconds for scanning
- [ ] Saw "Reality Check" buttons on images
- [ ] Clicked a button
- [ ] Saw "Scanning..." message
- [ ] Got a comparison slider result

## Example Test Pages

Good test pages:
- Instagram profile pages (public accounts)
- Fashion magazine websites
- News articles with photos
- Social media feeds
- Any page with clear face photos

Avoid:
- Pages with very small images (< 100px)
- Pages that block external scripts
- Pages with heavily filtered/altered images (may not detect as faces)

