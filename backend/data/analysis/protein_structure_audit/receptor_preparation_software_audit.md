# Receptor-preparation software availability audit

Audit date: 2026-12-17

Scope: existing DiscDockNet backend virtual environment, active system executables and common Windows installation locations. No software was installed or modified.

## Executive summary

- **Backend .venv:** Gemmi 0.7.5 is installed.
- **Backend .venv:** Biopython, OpenMM, PDBFixer, PROPKA, PDB2PQR, Meeko, Vina Python package and Open Babel Python package are unavailable.
- **System PATH:** no Reduce, PROPKA, PDB2PQR, Vina or obabel/babel executable was found.
- **MGLTools 1.5.7:** Open Babel executables 2.3.2 are present outside PATH; MGLTools bundled Python 2.7.11 and Biopython 1.59 are present. Bundled PDB2PQR reports 1.2.1 from the included package. PDB2PQR/PROPKA/Open Babel Python usability may be incomplete or bundled-legacy.
- **No requested AutoDock Vina executable was found** in PATH or broad Program Files searches.

Metal-awareness ratings below distinguish general metal handling from robust, automatic receptor preparation. "Metal-aware" means explicit handling or support for metal components/coordination is available or expected; it does not imply a complete MMP13 2OW9 workflow.

## Tool table

| Tool | Installed/unavailable | Version observed | Metal-aware receptor preparation | Suitable for MMP13 2OW9 workflow |
|---|---|---|---|---|
| Gemmi | **Installed** in backend .venv | 0.7.5 | **Partial/direct coordinate support**, plus structural mmCIF categories and metal atoms; not a full receptor-preparation or protonation engine | **Suitable for parsing/inspection**, not sufficient alone for final metal-aware preparation |
| Biopython | **Unavailable** in backend .venv | — | Indirect; PDB/mmCIF parsing and structure manipulation possible, but metal/charge/coordination decisions are largely external | **Not currently suitable** in backend environment; MGLTools has legacy Biopython 1.59, but it is outside the backend .venv |
| OpenMM | **Unavailable** | — | Potentially metal-aware only with suitable force-field/parameters and custom templates | **Not currently suitable** until installed/configured and metal parameters established |
| PDBFixer | **Unavailable** | — | Structure cleanup/repair; metal handling depends on input and downstream force-field workflow | **Not currently suitable** |
| Reduce | **Unavailable**; no executable found | — | Primarily hydrogen placement; no dedicated general metal coordination policy | **Not currently suitable**; could be useful only as a protonation component in a broader metal-aware workflow if obtained and validated |
| PROPKA | **Unavailable** in backend .venv/PATH | — | pKa/protonation prediction generally, with metal-bound residue limitations; explicit metal-zone handling may require review | **Not currently suitable**; bundled legacy MGLTools PDB2PQR/PROPKA artifacts require separate usability validation |
| PDB2PQR | **Unavailable** as backend/PATH tool | MGLTools bundled package reports 1.2.1 | Primarily protonation/titration/charge assignment; metal and nonstandard coordination handling may be limited and requires validation | **Not currently suitable** for this workflow without a modern usable installation and explicit metal policy |
| Meeko | **Unavailable** | — | Ligand preparation and receptor-related docking preparation components can be metal-aware in some workflows, but Meeko itself is not a receptor/metal coordination engine | **Not currently suitable** |
| AutoDock Vina | **Unavailable**; no executable found | — | Docking engine; receptor metal/charge handling depends on prepared receptor and force-field/atom typing | **Not currently suitable** |
| Open Babel | **Executables present outside PATH**: MGLTools OpenBabel 2.3.2 | 2.3.2 | Format conversion and general chemistry support; limited explicit receptor-metal coordination handling | **Partially suitable for format/ligand chemistry**, not sufficient alone for MMP13 metal-aware receptor preparation |

## Detailed findings

### Gemmi

- Backend .venv: installed 0.7.5.
- Read-only mmCIF parsing has already been performed successfully.
- Supports coordinate categories, atom/residue/component inventory and structural categories.
- **Metal awareness:** explicit metals are representable and `_struct_conn` can be inspected, but there is no complete zinc/calcium force-field or protonation policy.
- **MMP13 suitability:** suitable for reproducible 2OW9 parsing and provenance; not sufficient for final receptor charge/parameterization.

### Biopython

- Backend .venv: unavailable.
- MGLTools 1.5.7 Python 2.7.11 environment reports Biopython 1.59.
- **Metal awareness:** parsing/manipulation only, with metal handling highly dependent on downstream code.
- **MMP13 suitability:** backend environment cannot use it now; legacy MGLTools package could support some PDB workflows but is not ideal for reproducible modern mmCIF processing.

### OpenMM

- Backend .venv: unavailable.
- No system executable/package was detected.
- **Metal awareness:** possible with appropriate force fields/templates; not automatic by default.
- **MMP13 suitability:** potentially useful for validation/simulation but not usable in the current environment.

### PDBFixer

- Backend .venv: unavailable.
- **Metal awareness:** cleanup only; metal identity/coordination is not a complete receptor-preparation solution.
- **MMP13 suitability:** not available.

### Reduce

- No executable found in PATH or broad Program Files search.
- **Metal awareness:** hydrogen placement tool; metal-bound residues and coordination shells require special scrutiny.
- **MMP13 suitability:** not usable from the current environment.

### PROPKA

- Backend .venv/PATH: unavailable.
- MGLTools 1.5.7 includes legacy PDB2PQR/PROPKA source artifacts, but no usable standalone executable was found on PATH and a modern usable package is not confirmed.
- **Metal awareness:** pKa/protonation methods may need careful handling around zinc/calcium coordination.
- **MMP13 suitability:** not currently established.

### PDB2PQR

- No backend/PATH PDB2PQR executable or Python package detected.
- MGLTools includes legacy bundled PDB2PQR 1.2.1 package/artifacts.
- **Metal awareness:** limited/legacy and should not be assumed to handle MMP13 zinc/calcium coordination reliably.
- **MMP13 suitability:** requires modern validation or an alternative workflow.

### Meeko

- Backend .venv: unavailable.
- No system executable/Python package detected.
- **Metal awareness:** ligand preparation/docking-support functionality may coexist with receptor metal handling, but Meeko is not a complete receptor metal-coordination engine.
- **MMP13 suitability:** not currently usable.

### AutoDock Vina

- No executable found in PATH or broad Program Files search.
- Backend .venv: no Vina Python package detected.
- **Metal awareness:** docking score and receptor atom typing depend on receptor preparation; Vina itself is not a metal-coordination reconstruction tool.
- **MMP13 suitability:** unavailable.

### Open Babel

- MGLTools 1.5.7 executables:
  - `OpenBabel-2.3.2\obabel.exe`
  - `OpenBabel-2.3.2\babel.exe`
  - Version: 2.3.2.
- The MGLTools Python `openbabel` module did not load because `_openbabel` DLL/loading dependencies were unavailable.
- **Metal awareness:** format conversion and ligand chemistry, with limited explicit receptor metal coordination handling.
- **MMP13 suitability:** partially suitable for legacy format conversion/ligand chemistry, not sufficient for complete receptor preparation.

## Available system executables

| Executable/category | Result |
|---|---|
| Backend .venv Python | Python 3.13.7 |
| System `python` | MGLTools Python 2.7.11 at `C:\Program Files (x86)\MGLTools-1.5.7\python.exe` |
| System `python3` | WindowsApps alias detected, not a reproducible assessed toolchain |
| Reduce | unavailable |
| PROPKA/PROPKA3 | unavailable |
| PDB2PQR/PDB2PQR30 | unavailable |
| Vina/qvina | unavailable |
| obabel/babel PATH | unavailable; MGLTools copies exist outside PATH |

## MMP13 2OW9 workflow suitability

**Currently available for useful read-only/coordinate work**

- Gemmi 0.7.5:
  - raw mmCIF parsing;
  - chain/component/metal/alternate-location inventory;
  - `_struct_conn` category access.

**Not currently available for a complete MMP13 receptor rebuild**

- metal-aware protonation/charge assignment;
- modern PDBFixer/OpenMM/PDB2PQR/PROPKA workflow;
- ligand preparation with Meeko;
- docking validation with Vina;
- complete MGLTools legacy environment usability.

**Partial legacy MGLTools tools**

- Open Babel 2.3.2 executables.
- Biopython 1.59.
- Bundled PDB2PQR 1.2.1 artifacts.
- Usability of bundled Python bindings should be separately validated before selecting them for metal-aware work.

## Read-only conclusion

The only requested tool confirmed installed in the existing backend .venv is **Gemmi 0.7.5**. No complete modern metal-aware MMP13 receptor-preparation stack is established. Legacy MGLTools components exist on the system, but key executables are not on PATH and Python binding usability is incomplete/legacy.

The project should not assume a complete receptor-preparation environment is available until software provenance, versions and metal handling are established.
