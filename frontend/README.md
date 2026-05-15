# YqpalAI Frontend

## Run locally (Windows PowerShell)

1. Install dependencies:

```powershell
$env:Path = "c:\Users\nazar\YqpalAI\.node\node-v18.18.1-win-x64;" + $env:Path
..\.node\node-v18.18.1-win-x64\npm.cmd install
```

2. Set backend URL:

```powershell
$env:VITE_API_BASE_URL="http://127.0.0.1:8000"
```

Set `VITE_API_BASE_URL` to the backend origin only. The frontend client now
appends the canonical `/api/v1` prefix automatically.

3. Start frontend:

```powershell
$env:Path = "c:\Users\nazar\YqpalAI\.node\node-v18.18.1-win-x64;" + $env:Path
..\.node\node-v18.18.1-win-x64\npm.cmd run dev
```

4. Production build:

```powershell
$env:Path = "c:\Users\nazar\YqpalAI\.node\node-v18.18.1-win-x64;" + $env:Path
..\.node\node-v18.18.1-win-x64\npm.cmd run build
```

5. E2E verification:

```powershell
$env:Path = "c:\Users\nazar\YqpalAI\.node\node-v18.18.1-win-x64;" + $env:Path
..\.node\node-v18.18.1-win-x64\npm.cmd run build
..\.node\node-v18.18.1-win-x64\npm.cmd run e2e
```

`npm run e2e` uses Playwright to start `vite preview` on `http://127.0.0.1:3000` automatically.

## Manual verification flow

1. Login with a provisioned account (public registration is disabled).
2. Open `Model Patients` (`/model-patients`).
3. Select cancer type, form fields are loaded from `/api/v1/model-schema/{cancer_type}`.
4. Fill Clinical + Immune + Genes (binary) fields and save.
5. Open `Model Predictions` (`/model-predictions`), select patient and drugs, run prediction.
6. Confirm result table sorted by probability and includes `missing_required_features`.
7. Open `Model Prediction History` and details page.

## Auth behavior

- Access token is stored in `localStorage`.
- All protected requests send `Authorization: Bearer <token>`.
- If backend returns `401`, token is cleared and frontend redirects to `/login`.
- Director doctor-creation requests send credentials in JSON request bodies, not query parameters.

## Active routes

- `/dashboard`
- `/model-patients`
- `/model-predictions`
- `/model-predictions/history`
- `/model-predictions/:id`
- `/admin` (admin only)
