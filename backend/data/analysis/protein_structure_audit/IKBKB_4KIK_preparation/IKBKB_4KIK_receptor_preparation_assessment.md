# IKBKB 4KIK focused receptor-preparation assessment

**Status: BLOCKED — candidate receptor PDBQT not produced.**

This directory contains a preserved copy of the original input and read-only assessment outputs only. No receptor PDBQT was generated. No docking was run.

## Environment verification

- AutoDock Vina: `C:\Vina\vina.exe --version` returned **AutoDock Vina v1.2.7**.
- `.venv311` Python: 3.11.9.
- `.venv311` Meeko: 0.8.0.
- `.venv311` Gemmi: 0.7.5.
- ProDy was not found in `.venv311`; direct Meeko `--read_with_prody` PDB/mmCIF input is not available.
- No complete modern PDB2PQR/PROPKA/PDBFixer/repair stack was established.

## Input preservation

- Original: `backend/data/raw/protein_structures/4KIK.cif`
- Preserved copy: `4KIK_original_copy.cif`
- Original SHA-256: `7b386bcfadefd88bfa60dea60880af16c9bb358e9118dba3ccdcc2bca490d2d3`
- Copy SHA-256: `7b386bcfadefd88bfa60dea60880af16c9bb358e9118dba3ccdcc2bca490d2d3`

## Deposited/observed structure

- Experimental method: X-ray diffraction.
- Resolution: 2.83 Å.
- Observed chains: A 619 polymer residues; B 650.
- PDBx assembly: PISA author-and-software-defined dimeric assembly, count 2.
- KSA: chain A residue 800 and chain B residue 700.
- No deposited metal is reported.
- Nearby waters in the coordinate extraction: HOH915 and HOH960 are within 8 Å of KSA A800; HOH915/960 are 7.54/7.30 Å away, not within 5 Å.

## KSA A800 pocket

Derived 5 Å neighborhood already reported:

LEU21, GLY22, THR23, VAL29, ALA42, LYS44, GLU61, VAL74, MET96, GLU97, TYR98, CYS99, GLY102, ASP103, GLU149, ASN150, VAL152, ILE165 and ASP166.

Derived 8 Å chain-A neighborhood additionally includes GLU19, ARG20, GLY27, ASN28, ILE30, ARG31, ILE41, ILE43, MET65, ALA75, LEU94, ALA95, GLN100, GLY101, LEU104, ARG105, LYS106, ASP145, LYS147, PRO148, LEU153, GLN154, LYS163, ILE164, LEU167 and GLY168.

These are coordinate proximity inventories, not interaction or density evidence.

## Missing residues and atoms relevant to the pocket

### Deposited unobserved-residue metadata

Chain A metadata includes unobserved residues:

- auth residues 24–26 (GLY24, GLY25, PHE26);
- auth residues 85–88 (ASN85, LEU86, ALA87, PRO88).

Both ranges are in or adjacent to the broader chain-A neighborhood:

- observed GLY27 is 5.74 Å from KSA A800;
- observed ALA95 is 7.24 Å and LEU94 is 5.36 Å from KSA;
- residues 85–88 have no coordinates, so exact proximity cannot be calculated.
- residues 24–26 have no coordinates, so exact proximity cannot be calculated.

The 85–88 metadata and 24–26 metadata are therefore unresolved candidates for pocket/loop context. They must not be interpreted as proven 5 Å/8 Å residues.

The PDBx category has 85 unobserved records overall. Exact pocket relevance of all records requires mapping, but the four groups in the 19–168 pocket region are the immediate concern.

### Observed missing backbone/side-chain atoms

No complete residue-template audit was performed in this report. The user requested “missing atoms relevant to pocket,” and there is no reliable standard-template inference in the supplied project evidence. Missing atoms should not be inferred solely from templates. A coordinate/file-level residue atom inventory is needed before PDBQT export.

## Chain-B contribution

No chain-B polymer residue was within 8 Å of KSA A800 in the coordinate scan.

This result does not establish that chain B can be removed:

- The deposited PDBx assembly is dimeric.
- Interface residues not within 8 Å of the ligand may still affect dimer stability or kinase conformation.
- Chain-B KSA B700 and dimer context may be relevant to receptor biology.
- No interface calculation or primary density evidence was supplied.

**Chain-A pocket necessity:** no coordinate chain-B residue contributes within 8 Å to KSA A800.
**Structural dimer necessity:** unresolved; not proven necessary for the selected pocket, and not proven unnecessary.

## Alternate conformations

Only a HIS380 A/B altloc inventory was found in the coordinate scan:

- HIS380 N, CA, C, O, CB, CG, ND1, CD2, CE1 and NE2 have A/B conformers at occupancy 0.5.
- HIS380 is distant from KSA A800 and is not listed in the 8 Å neighborhood.

No alternate conformations were identified in the KSA A800 neighborhood in the inspected coordinate scan. Absence of a nearby altloc should be reconfirmed from full atom inventory.

## KSA and nonstandard residues

- KSA A800 is present with 35 atoms and should be removed from a receptor PDBQT under a documented receptor/reference policy; reference coordinates must be preserved.
- KSA B700 should remain in the structure inventory unless a documented monomer policy is applied.
- SEP is present: A257, B177 and B181. Meeko residue-chem-template data contains SEP templates, but compatibility for this exact deposition and PDB conversion should be tested from a converted PDB, not assumed.
- KSA/nonstandard-component handling should not silently convert or delete residues.

## Protonation, hydrogen, charge and Meeko compatibility

- A validated pH/protonation policy is required.
- Hydrogen addition and charge assignment require an established workflow.
- SEP handling and KSA removal need residue/component-specific review.
- Meeko 0.8.0 supports PDB PDBQT preparation and packaged templates, but direct mmCIF support is blocked by absent ProDy.
- Gemmi can export PDB for inspection/conversion, but an export and re-read PDBQT compatibility validation is separate work.
- Missing residues 24–26 and85–88 cannot be silently modeled or repaired.

## GO/NO-GO blocker

**NO-GO for candidate receptor PDBQT generation.**

The immediate blocker is that deposition metadata indicates unobserved chain-A residues 24–26 and85–88 in loops adjacent to/within the broader pocket region; no coordinates exist and exact repair/relevance cannot be established from this audit. Modeling or omitting them would be an unsupported repair assumption.

Additional unresolved items:

- dimer versus monomer receptor scope;
- exact missing-pocket atom inventory;
- nearby water density/support;
- HIS380 altloc policy (distant but model completeness);
- protonation/charge/PDBQT workflow;
- Meeko compatibility after PDB conversion.

No candidate receptor PDBQT was produced.
