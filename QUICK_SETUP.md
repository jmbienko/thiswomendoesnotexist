# Quick Setup Steps - Do This Now!

## Your Project Info
- **Project ID:** `polished-core-415511`
- **Current Account:** jmbienko@gmail.com

## Step 1: Enable Vertex AI API (Web Console)

Since CLI permissions are limited, let's use the web console:

1. **Open this link directly:**
   https://console.cloud.google.com/apis/library/aiplatform.googleapis.com?project=polished-core-415511

2. **Click the big blue "ENABLE" button**
   - Wait 30-60 seconds for it to enable

3. **Enable Generative Language API (for Gemini):**
   https://console.cloud.google.com/apis/library/generativelanguage.googleapis.com?project=polished-core-415511
   - Click "ENABLE"

## Step 2: Authenticate for Application Default Credentials

Run this command in your terminal:

```bash
gcloud auth application-default login
```

This will:
- Open your browser
- Ask you to sign in
- Grant permissions for local apps to use GCP

**This is different from `gcloud auth login` - you need BOTH!**

## Step 3: Update Your Backend Code

Your project ID is already `polished-core-415511`, so update `backend/main.py`:

```python
PROJECT_ID = "polished-core-415511"  # Line 25
```

## Step 4: Verify Everything Works

After enabling APIs and authenticating, test with:

```bash
# Check if APIs are enabled
gcloud services list --enabled --project=polished-core-415511 | grep aiplatform

# Test authentication
gcloud auth application-default print-access-token
```

## Step 5: Start Your Backend

```bash
cd backend
source venv/bin/activate  # if you created a venv
pip install -r requirements.txt  # if not already installed
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

## Troubleshooting

**If you get "Permission denied" errors:**
- Make sure you're using an account that has Owner or Editor role on the project
- You might need to switch accounts: `gcloud config set account YOUR-EMAIL@example.com`

**If APIs won't enable:**
- Check that billing is enabled on the project
- Go to: https://console.cloud.google.com/billing?project=polished-core-415511


