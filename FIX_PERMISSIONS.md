# Fix Vertex AI Permissions Error

## The Error
```
Permission 'aiplatform.endpoints.predict' denied
```

## Solution: Grant Vertex AI User Role

You need to grant your account (`jmbienko@gmail.com`) the **Vertex AI User** role.

### Option 1: Via GCP Console (Recommended)

1. **Go to IAM & Admin:**
   - Open: https://console.cloud.google.com/iam-admin/iam?project=polished-core-415511
   - Or: GCP Console → IAM & Admin → IAM

2. **Find Your Account:**
   - Look for `jmbienko@gmail.com` in the list
   - If you don't see it, click **"+ GRANT ACCESS"** at the top

3. **Add the Role:**
   - Click **"Edit"** (pencil icon) next to your email
   - OR click **"+ GRANT ACCESS"** and enter: `jmbienko@gmail.com`
   - Click **"+ ADD ANOTHER ROLE"**
   - Search for: `Vertex AI User`
   - Select: **"Vertex AI User"** (roles/aiplatform.user)
   - Click **"SAVE"**

4. **Wait a few minutes** for permissions to propagate

### Option 2: Ask Project Owner/Admin

If you don't have access to IAM settings, ask someone with **Owner** or **IAM Admin** role to:
- Go to IAM & Admin → IAM
- Grant `jmbienko@gmail.com` the **"Vertex AI User"** role

### Option 3: Use Service Account (Alternative)

If you can't modify IAM, you can create a service account with the proper role:

1. **Create Service Account:**
   ```bash
   gcloud iam service-accounts create reality-check-sa \
     --display-name="Reality Check Service Account" \
     --project=polished-core-415511
   ```

2. **Grant Role to Service Account:**
   - Go to: https://console.cloud.google.com/iam-admin/serviceaccounts?project=polished-core-415511
   - Click on the service account
   - Go to "Permissions" tab
   - Click "GRANT ACCESS"
   - Add role: "Vertex AI User"
   - Save

3. **Create and Download Key:**
   ```bash
   gcloud iam service-accounts keys create ~/reality-check-key.json \
     --iam-account=reality-check-sa@polished-core-415511.iam.gserviceaccount.com
   ```

4. **Set Environment Variable:**
   ```bash
   export GOOGLE_APPLICATION_CREDENTIALS="$HOME/reality-check-key.json"
   ```

## Verify Permissions

After granting the role, wait 1-2 minutes, then test:

```bash
# Test Vertex AI access
python3 -c "
import vertexai
from vertexai.preview.generative_models import GenerativeModel
vertexai.init(project='polished-core-415511', location='us-central1')
model = GenerativeModel('gemini-1.5-flash')
print('✓ Permissions OK')
"
```

## Required Roles

For this project, you need:
- **Vertex AI User** (`roles/aiplatform.user`) - For using Gemini and Imagen
- **Service Usage Consumer** (`roles/serviceusage.serviceUsageConsumer`) - For using APIs (optional, but recommended)

## After Fixing

1. **Restart your backend:**
   ```bash
   cd backend
   uvicorn main:app --reload --host 0.0.0.0 --port 8000
   ```

2. **Try the extension again** - the error should be gone!

