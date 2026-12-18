# DiscDockNet

DiscDockNet is a hypothesis-generating molecular docking and network-analysis
workspace for intervertebral disc degeneration research.

## Implemented features

- FastAPI endpoints for health, ligand-efficiency scoring, consensus scoring,
  STRING/MCC network analysis and real Vina pipeline execution.
- Static/imported Curcumin-MMP-13 interaction results exposed through the
  backend.
- React, Vite and TypeScript frontend for overview/dashboard, docking,
  network, results and methodology pages.
- Ligand preparation workflow for selected PubChem compounds.
- Scientific disclaimers and preliminary-result transparency in the UI.

## Planned or not yet validated

- Validated, reproducible receptor preparation and docking inputs.
- A completed, scientifically defensible compound-target docking matrix.
- Additional target and ligand preparation workflows.

Validated docking is incomplete. Vina executable availability does not establish
that receptors or docking inputs are scientifically validated. The repository
does not contain 25 completed, validated docking experiments or 16 validated
targets.

The Curcumin-MMP-13 `-10.056 kcal/mol` value is a legacy preliminary
computational artifact with incomplete provenance. It is not reproducible from
the repository as validated docking and is not evidence of experimental
activity.

No trained transformer model is claimed or implemented here.

## Repository layout

```text
discdocknet/
├── backend/                 FastAPI application and tests
├── frontend/                React/Vite/TypeScript application
├── discdocknet_backend/     additional/legacy backend tree
└── discdocknet_backend.zip  archived duplicate package
```

## Backend setup

Python 3.11 is the documented environment for the active verification workflow.
From the repository root:

```powershell
cd backend
python -m venv .venv311
.\.venv311\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Start the API from `backend/`:

```powershell
uvicorn discdocknet.api:app --reload --host 127.0.0.1 --port 8000
```

The API defaults to `http://127.0.0.1:8000`.

## Frontend setup

From the repository root:

```powershell
cd frontend
npm install
npm run dev
```

The frontend is normally available at `http://127.0.0.1:5173`.

Set `VITE_API_URL` to override the API base URL, for example:

```text
VITE_API_URL=http://127.0.0.1:8000
```

The backend CORS configuration permits frontend origins
`http://127.0.0.1:5173` and `http://localhost:5173`. If a different frontend
origin or host is used, update CORS deliberately.

## Verification

Backend tests:

```powershell
cd backend
.\.venv311\Scripts\python.exe -m pytest -q
```

Frontend build:

```powershell
cd frontend
npm run build
```

## Scientific limitations

Docking scores and network analyses are hypothesis-generating. They do not
establish pharmacological activity or replace experimental/structural
validation. Receptor preparation, local density/map fit, protonation, charges,
atom typing, component retention and docking-box provenance must be reviewed
before results are treated as reproducible docking.
