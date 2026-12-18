# DiscDockNet Backend

The DiscDockNet backend exposes FastAPI endpoints for scoring, STRING network
analysis, MCC hub ranking, and real AutoDock Vina docking runs.

## API areas

- `GET /health` - service and disclaimer status
- `POST /scoring/ligand-efficiency`
- `POST /scoring/consensus`
- `POST /network/string`
- `POST /pipeline/run`
- `GET /interactions/curcumin-mmp13`

## Setup

The verified active environment uses Python 3.11:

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

## Static/imported Curcumin-MMP-13 interaction record

`GET /interactions/curcumin-mmp13` serves the repository's static/imported
`data/results/curcumin_mmp13_plip.json` record. It is not evidence of a
reproducible `/pipeline/run` session.

The stored `-10.056 kcal/mol` value is a legacy preliminary computational
artifact with incomplete docking provenance. It should not be presented as
validated docking or experimental evidence.

## Vina and receptor readiness

The backend can execute `/pipeline/run` with supplied Vina-compatible PDBQT
inputs and a docking box. Availability of an AutoDock Vina executable does not
establish receptor readiness: receptor preparation, component/chain/water
policy, missing residues, protonation, charges and atom typing remain separate
scientific validation requirements.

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

## Reproducible PubChem ligand preparation

The ligand preparation workflow retrieves the five named compounds by their
verified PubChem Compound IDs (CIDs), saves the downloaded SDF records under
`data/raw/ligands/`, and writes hydrogenated/optimized SDF plus Meeko-generated
PDBQT files under `data/prepared/`. Outputs use CID-qualified names and do not
replace the existing `Curcumin.pdbqt` or `data/raw/Curcumin.sdf`.

Verified PubChem identifiers:

| Compound | PubChem CID |
| --- | ---: |
| Curcumin | 969516 |
| Quercetin | 5280343 |
| Resveratrol | 445154 |
| Melatonin | 896 |
| Baicalein | 5281605 |

Run from the `backend` directory using the environment that has the declared
RDKit and Meeko requirements:

```bash
python -m discdocknet.ligand_prep
```

The workflow requests the PubChem 3D SDF record first and uses the PubChem 2D
record only when the 3D record is unavailable. It preserves the exact retrieved
record in `data/raw/ligands/`, adds explicit hydrogens with RDKit, generates
coordinates deterministically with ETKDGv3 (seed 2026) only for 2D inputs, and
minimizes geometry with MMFF94s (UFF only if MMFF parameters are unavailable).
RDKit-derived formula and molecular weight are checked against PubChem
properties before Meeko creates the PDBQT output. Source URLs, CIDs, source
InChIKeys, source SDF SHA-256 hashes, prepared SDF/PDBQT SHA-256 hashes, actual
heavy-atom counts, preparation settings, software versions, and output paths
are recorded in `data/prepared/ligand_preparation_manifest.json`. Successful
file paths and heavy-atom counts are synchronized to
`data/study_manifest.json`; target/site metadata is not changed.

The source SDF structure is checked against the CID’s PubChem formula,
molecular-weight precision, and InChIKey, plus the configured expected
InChIKey. PDBQT validation checks atom-record fields, finite coordinates and
partial charges, supported AutoDock/Vina atom types, exact heavy-atom coverage,
ROOT/ENDROOT structure, balanced BRANCH/ENDBRANCH records, and TORSDOF
consistency. All replacement files and manifests are first created and
validated in a temporary staging directory. A failed fetch, preparation, or
validation leaves the active files and manifests untouched. `--overwrite`
backs up the previous generation under `data/backups/` only after staging
succeeds, then atomically replaces each file; a replacement error triggers
rollback from those backups. The existing Curcumin files remain untouched
because generated outputs use distinct CID-qualified filenames.

Chemical-form limitation: the current workflow retains PubChem's recorded
chemical form and adds hydrogens according to that structure. It performs no
pH-based protonation-state selection and no tautomer enumeration. The chosen
form is therefore a preparation assumption, not a biologically validated
protonation or tautomer state.

This workflow only prepares ligand structures; it never runs protein docking
and does not mark structures or binding sites as experimentally validated.
PubChem structures are database records and the generated conformers and
PDBQT files are computational preparation products, not experimentally
validated structures. Offline tests cover both local 2D and 3D ethanol
fixtures, torsion-tree validation, and overwrite failure/rollback paths using
mocked PubChem responses:

```bash
python -m pytest -q
```
