# MarketMate AI – Smart Marketing Assistant for Small Businesses

The latest simplified **MarketMate AI** application lives in `marketmate-ai/`, and the repository root (`app.py`, `vercel.json`, `requirements.txt`) now points directly to it.

## Run Locally (Windows)
Double-click `run.bat` (in either the root folder or `marketmate-ai/`) or run:
```powershell
.\.venv\Scripts\python.exe marketmate-ai\app.py
```

## Deploy the New Version on Vercel
If your Vercel project previously deployed the old version from this repository:

### Option 1: Keep Root Directory as `.` (Push & Redeploy)
1. Commit and push the updated root files (`app.py`, `vercel.json`, `requirements.txt`, `marketmate-ai/`) to your GitHub repository.
2. Vercel will automatically redeploy the **new** MarketMate AI interface (`app.py` now loads `marketmate-ai/app.py`).
3. *(Optional)* In Vercel **Project Settings → Environment Variables**, add `GEMINI_API_KEY` (and `SECRET_KEY`) and click **Redeploy**.

### Option 2: Set Vercel Root Directory to `marketmate-ai`
1. In your Vercel project dashboard, go to **Settings → General → Root Directory**.
2. Click **Edit**, enter `marketmate-ai`, and click **Save**.
3. Go to **Deployments** → open the `...` menu on the latest deployment → click **Redeploy**.
