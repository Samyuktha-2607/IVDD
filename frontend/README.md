# DiscDockNet Frontend

The existing frontend is a React, Vite and TypeScript application with Tailwind
styles. It provides overview, dashboard, docking, network, results and
methodology pages.

## Install and run

```powershell
cd frontend
npm install
npm run dev
```

The development server is normally available at `http://127.0.0.1:5173`.

## Build

```powershell
npm run build
```

## Backend API URL

Set `VITE_API_URL` to override the frontend API base URL:

```text
VITE_API_URL=http://127.0.0.1:8000
```

If no override is provided, the frontend uses `http://127.0.0.1:8000`.

The backend CORS configuration currently permits
`http://127.0.0.1:5173` and `http://localhost:5173`. A different frontend origin
requires a corresponding CORS update.

## Scientific-status presentation

Static/imported Curcumin-MMP-13 interaction data is displayed separately from
browser-session results returned by `/pipeline/run`. The legacy Curcumin-MMP-13
`-10.056 kcal/mol` score is labelled preliminary and unvalidated. Consensus
examples are illustrative placeholders, not completed docking results.

Validated docking is incomplete; receptor preparation and reproducible docking
inputs remain pending.
