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

## Five-by-five batch docking

`data/study_manifest.json` lists the five study compounds and targets. Paths
are relative to that manifest. A pair is run only when both PDBQT files exist
and contain plausible atom records, and its target site is marked `validated`
with a finite three-dimensional center, positive box dimensions, confidence,
provenance, evidence, and at least one reference. Missing or invalid inputs
and incomplete site metadata are recorded as skipped pair records; no
structure or site information is inferred. These automated metadata checks
do not establish scientific validity.

After updating the manifest with reviewed inputs and target-specific site
provenance, run from the `backend` directory:

```bash
python -m discdocknet.batch
```

Each invocation creates a new timestamped directory under
`data/results/batch/`, with one JSON record per compound-target pair, pose
PDBQT files for completed runs, and a `batch_summary.json`. To choose an
output directory, use `--output-dir`; it must not already exist. Docking
parameters can be set with `--exhaustiveness` and `--seed`. The batch module
queries the configured Vina executable version before starting eligible jobs.
The checked-in manifest intentionally leaves unverified site geometry and
missing structures unset, so it reports skipped pairs and does not start
docking until those fields are supplied and validated.
