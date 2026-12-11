# DiscDockNet Backend

The DiscDockNet backend exposes FastAPI endpoints for scoring, STRING network
analysis, MCC hub ranking, and real AutoDock Vina docking runs.

## Setup

```bash
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
uvicorn discdocknet.api:app --reload
```

## API areas

- `GET /health` - service and disclaimer status
- `POST /scoring/ligand-efficiency`
- `POST /scoring/consensus`
- `POST /network/string`
- `POST /pipeline/run`

Docking endpoints execute Vina only when valid PDBQT receptor and ligand files
and a docking box are supplied. No docking values are hardcoded or fabricated.
