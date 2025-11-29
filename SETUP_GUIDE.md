# Google Cloud Setup Guide for Reality Check

## Step 1: Enable Vertex AI API

### Option A: Via Web Console (Recommended - Visual)

1. **Go to Google Cloud Console**
   - Visit: https://console.cloud.google.com/
   - Make sure you're logged in with your Google account

2. **Select or Create a Project**
   - Click the project dropdown at the top (next to "Google Cloud")
   - Either select an existing project OR click "New Project"
   - If creating new: Give it a name (e.g., "reality-check") and click "Create"
   - **Note your Project ID** (shown under the project name)

3. **Enable Vertex AI API**
   - In the search bar at the top, type: "Vertex AI API"
   - Click on "Vertex AI API" from the results
   - Click the **"Enable"** button
   - Wait for it to enable (may take 30-60 seconds)

4. **Enable Generative AI API (if needed)**
   - Search for "Generative Language API" or "AI Platform"
   - Enable it as well (some features may require this)

### Option B: Via gcloud CLI

```bash
# Set your project (replace with your actual project ID)
gcloud config set project YOUR-PROJECT-ID

# Enable Vertex AI API
gcloud services enable aiplatform.googleapis.com

# Enable Generative AI API (for Gemini)
gcloud services enable generativelanguage.googleapis.com
```

## Step 2: Authenticate with gcloud

### Method 1: Application Default Credentials (Recommended for Local Development)

```bash
gcloud auth application-default login
```

This will:
1. Open your browser
2. Ask you to sign in with your Google account
3. Grant permissions
4. Store credentials locally for your applications to use

**This is what you need for the FastAPI backend!**

### Method 2: Service Account (For Production/CI)

If you prefer using a service account:

1. **Create a Service Account:**
   ```bash
   gcloud iam service-accounts create reality-check-sa \
     --display-name="Reality Check Service Account"
   ```

2. **Grant Permissions:**
   ```bash
   gcloud projects add-iam-policy-binding YOUR-PROJECT-ID \
     --member="serviceAccount:reality-check-sa@YOUR-PROJECT-ID.iam.gserviceaccount.com" \
     --role="roles/aiplatform.user"
   ```

3. **Create and Download Key:**
   ```bash
   gcloud iam service-accounts keys create ~/reality-check-key.json \
     --iam-account=reality-check-sa@YOUR-PROJECT-ID.iam.gserviceaccount.com
   ```

4. **Set Environment Variable:**
   ```bash
   export GOOGLE_APPLICATION_CREDENTIALS="$HOME/reality-check-key.json"
   ```

## Step 3: Verify Your Setup

### Check Your Current Project

```bash
gcloud config get-value project
```

### Check if APIs are Enabled

```bash
gcloud services list --enabled | grep aiplatform
```

### Test Authentication

```bash
gcloud auth application-default print-access-token
```

If this returns a token, authentication is working!

## Step 4: Update Your Backend Code

After you have your Project ID, update `backend/main.py`:

```python
PROJECT_ID = "your-actual-project-id"  # Replace this line (around line 25)
```

## Step 5: Enable Billing (Required for Vertex AI)

⚠️ **Important:** Vertex AI requires billing to be enabled on your project.

1. Go to: https://console.cloud.google.com/billing
2. Link a billing account to your project
3. Vertex AI has a free tier, but billing must be enabled

## Troubleshooting

### "API not enabled" error
- Make sure you enabled both Vertex AI API and Generative Language API
- Wait a few minutes after enabling - it can take time to propagate

### "Permission denied" error
- Make sure you ran `gcloud auth application-default login`
- Check that your account has the right permissions in the project

### "Billing not enabled" error
- You must enable billing (even if you stay within free tier)
- Go to Cloud Console → Billing → Link billing account

### "Project not found" error
- Verify your PROJECT_ID is correct
- Make sure you're using the Project ID (not the project name)
- Check: `gcloud config get-value project`

## Quick Verification Script

Run this to verify everything is set up:

```bash
# Check project
echo "Current project: $(gcloud config get-value project)"

# Check authentication
echo "Testing auth..."
gcloud auth application-default print-access-token > /dev/null 2>&1 && echo "✓ Authentication OK" || echo "✗ Authentication failed - run: gcloud auth application-default login"

# Check APIs
echo "Checking APIs..."
gcloud services list --enabled --filter="name:aiplatform.googleapis.com" | grep -q aiplatform && echo "✓ Vertex AI API enabled" || echo "✗ Vertex AI API not enabled"
```


