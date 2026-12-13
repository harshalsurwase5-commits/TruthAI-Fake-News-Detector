# TruthAI deployment: Vercel frontend + Railway backend

Deploy the backend first, then the frontend. The original UI and analysis logic are unchanged.

## 1. Deploy backend on Railway
1. Push this project folder (`TruthAI`) to a GitHub repository.
2. In Railway, create a project from that repository. Set the service **Root Directory** to `/TruthAI` (or the repository root if the files inside TruthAI were uploaded directly).
3. Railway will use `requirements.txt` and the included `Dockerfile`. If you configure a start command manually, use: `waitress-serve --listen=0.0.0.0:$PORT backend.app:app`
4. Add a public domain in Railway (Settings / Networking).
5. Confirm `https://YOUR-RAILWAY-DOMAIN/api/health` returns JSON with `status: ok`.

## 2. Configure the frontend API URL
1. Open `frontend/config.js`.
2. Replace `https://YOUR-RAILWAY-DOMAIN.up.railway.app` with the exact Railway public URL (no trailing slash).
3. Commit and push this change.

## 3. Deploy frontend on Vercel
1. Import the same GitHub repository into Vercel.
2. Set **Root Directory** to `TruthAI/frontend` (or `frontend` if the repository root already contains the contents of TruthAI).
3. Framework Preset: **Other**. Build command: leave blank. Output Directory: `.`. Install command: leave blank.
4. Deploy and copy the exact Vercel origin, e.g. `https://truthai.vercel.app` (no path or trailing slash).

## 4. Allow Vercel in Railway
1. Open the Railway backend service Variables.
2. Add `FRONTEND_ORIGIN` with the exact Vercel origin, e.g. `https://truthai.vercel.app`. For a Vercel preview domain too, use comma-separated origins.
3. Redeploy/restart the Railway service if it does not restart automatically.

## 5. Test
- Open the Vercel website.
- The status should show **Model engine online**.
- Try the built-in sample claims and submit one.
- If the model does not connect, check that `config.js` contains the correct Railway URL and that `FRONTEND_ORIGIN` exactly matches the Vercel origin.

## Notes
- Do not put API keys or secrets in `frontend/config.js`; it is public browser code.
- The optional GPT explanation remains unavailable unless the backend is separately configured with its required secret.
- This app is an educational screening prototype, not an authoritative fact-checking service.
