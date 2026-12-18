# IL1B 8C3U receptor-preparation decision report

**Status: Read-only decision report. No receptor was generated, no structure was modified, no docking was performed.**

## Evidence basis

- Original source: `backend/data/raw/protein_structures/8C3U.cif`
- Structural completeness report: `8C3U_structural_completeness_report.md`
- Structural completeness JSON: `8C3U_structural_completeness.json`
- Binding-site decision report: `binding_site_decision_report.md`
- Conversion validation report: `8C3U_conversion_validation_report.md`
- Temporary PDB: `8C3U_conversion_validation_NON_PRODUCTION.pdb`
- Software audit: `receptor_preparation_software_audit.md`

This document distinguishes:

- **Deposited/coordinate evidence:** categories and coordinates present in 8C3U.
- **Derived proximity:** residue/water/ligand distances calculated from coordinates.
- **Assumption:** a scientific choice not established solely by the deposited coordinates.

No deposited map or primary density file is supplied in this audit. Therefore, no water-retention, protonation or missing-residue decision should be presented as experimentally validated.

## Executive decision

**NO-GO for scientifically defensible receptor preparation using the currently established environment and evidence.**

The coordinates are available and the PDB conversion checks passed for checked coordinate/inventory criteria, but final receptor preparation is blocked by unresolved assembly scope, chain-contribution policy, deposited-water interaction review, protonation/hydrogen policy, missing terminal SER153 and the absence of a documented modern protonation/repair/PDBQT receptor workflow.

Technical Meeko PDB conversion/PDBQT export may be possible after a validated PDB route, but this decision report does not claim receptor readiness.

## 1. Chains A and B and biological assembly

### Evidence

- The asymmetric coordinate model contains polymer chains A and B and T9C A201/B201.
- `_pdbx_struct_assembly` records assemblies 1 and 2 as author-defined, with oligomeric details **monomeric** and count 1.
- Assembly generator 1 uses asym IDs A,C,E and assembly generator 2 uses B,D,F.
- The only deposited operation is identity.
- Cross-chain coordinates show that chain-B residues MET20, SER21, GLY22, PRO23 and LYS63 are within 5 Å of T9C A201. The analogous cross-chain neighborhood for B201 was not established as symmetric from the same coordinate search, so symmetry should not be assumed.
- Both chains have the same deposited sequence/entity 1 context and very similar 152 observed polymer residue counts.
- Structural-completeness output is limited and should not be interpreted as density validation.

### Assessment

The deposited PDBx assembly records do **not** define an explicit biological dimer assembly: each author assembly is monomeric. The crystallographic asymmetric unit contains A/B material, and coordinate proximity can indicate crystallographic or dimer-relevant cross-chain environment, but it does not by itself prove biological oligomeric state.

**Recommendation:** retain chains A and B for an explicit two-chain/asymmetric-unit receptor only if the project adopts a defensible dimer hypothesis supported by biological/assembly evidence outside the supplied PDBx metadata. Until that evidence is established, do not describe A/B retention as a verified biological dimer requirement.

If the intended receptor scope is a dimer/pocket model, both chains should be retained and cross-chain A-to-B and B-to-A contributions should be evaluated. If monomer work is selected, it requires a documented scientific rationale and sensitivity analysis; the A/B coordinate environment should not be silently discarded.

**Assumption to resolve:** biological relevance of A/B dimerization for IL1B docking. The supplied PDBx records alone favor monomer author assemblies rather than a deposited dimer assembly.

## 2. T9C removal and reference-coordinate preservation

### Evidence

- T9C A201 and B201 are both present and contain 35 atoms.
- One T9C copy is associated with each modeled chain.

### Recommendation

Before receptor PDBQT export, remove T9C from the receptor coordinate set under a documented, reproducible chain/residue policy, while preserving T9C coordinates independently as reference ligand/box evidence.

- Save or retain both T9C A201 and B201 chain/residue provenance.
- Do not silently average, merge or choose one T9C copy.
- Preserve original coordinates, atom names, element/altloc/occupancy information and source identity outside the receptor component set.
- The docking box and reference alignment should be defined from the intended selected T9C site, not from a merged A/B ligand.
- If only chain A is selected for receptor use, T9C A201 should be the default reference candidate unless A/B cross-chain or density evidence supports B201.

This is a preparation design recommendation, not evidence that T9C should be assigned to only one site.

## 3. Crystallographic waters

### Evidence

Within 5 Å of T9C A201:

- Chain A: HOH314, 315, 323, 327, 339, 345, 366, 379, 387.
- Chain B: HOH314, 324.

Within 5 Å of T9C B201:

- Chain B: HOH306, 310, 319, 323, 328, 330, 332, 354, 373, 396, 397.
- No A-chain waters are listed by the available coordinate scan for B201 within 5 Å.

Distances alone do not establish hydrogen bonds or whether a water is ligand-bound, protein-bound, displaced, catalytic or incidental.

### Recommendation

Use a residue- and interaction-level review rather than retain/remove all waters:

1. **Candidate retain:** waters with defensible electron-density/support and direct ligand/protein bridging roles should be retained for the selected site.
2. **Candidate exclude:** waters not supported for the chosen receptor scope, weak/alternate/poor-density waters, and waters that duplicate another retained solvent network.
3. **No automatic retention:** proximity to T9C or a distance under 5 Å is not sufficient.
4. **No automatic removal:** tightly positioned waters may be structurally or mechanistically relevant.

Priority checks:

- Calculate heavy-atom distances to candidate ligand atoms and receptor hydrogen-bond donors/acceptors.
- Review water-protein/T9C/protein bridging geometry and occupancy/altloc.
- Check primary density/support; none is supplied here.
- Define whether waters are rigid receptor atoms or omitted solvent.
- Re-evaluate chain-specific numbering because PDB and mmCIF chain/residue identity should not be assumed interchangeable.

For A201, HOH315, 323 and 345 are especially close (approximately 2.60–2.83 Å), but closeness alone is not evidence of a validated hydrogen bond. For B201, HOH310, 323, 328 and 354 are especially close (approximately 2.56–2.85 Å), but require the same interaction/density review.

Cross-chain waters HOH314/324 near A201 and chain-B water set near B201 require documented chain-specific inclusion policy.

## 4. Protonation and hydrogen addition

### Evidence

- Source coordinates are not protonated at a sufficient level for a documented receptor PDBQT workflow.
- Installed environment lacks a complete modern PDB2PQR/PROPKA/Reduce-style repair/protonation stack.
- Meeko receptor tooling has charge and residue-template support but should not be equated with a validated pH-dependent protonation workflow.
- T9C protonation/tautomer state is separate and not established here.

### Recommendation

Before receptor PDBQT export:

- Select and document pH.
- Establish histidine, cysteine, acidic/basic residue and terminal ionization policies.
- Reconcile missing atoms and protonation around both T9C sites.
- Use a validated protonation/structure-preparation workflow, not generic coordinate export.
- Review explicit hydrogen addition and metal/nonstandard component handling.
- Validate ligand/reference T9C protonation independently; do not infer it from receptor preparation.

No defensible protonation decision can be made from this read-only audit alone.

## 5. Missing terminal SER153

### Evidence

- Deposited entity sequence length: 153.
- Chains A and B each have 152 observed polymer residues.
- `_pdbx_unobs_or_zero_occ_residues` maps SER153 for author chain A/label asym A and author chain B/label asym B.
- SER153 has no coordinates.
- It is not in the 5 Å or 8 Å coordinate neighborhoods of T9C A201/B201 because there are no coordinates to calculate.

### Recommendation

- Do not claim that SER153 is near or far from either T9C site.
- Do not terminal-repair or model-build SER153 from a standard sequence template in this read-only phase.
- Decide whether terminal extension is required based on scientific receptor scope and whether terminal SER153 can affect chain termini/interface/solvent or local pocket.
- If modeled later, the method, template, side-chain/protonation policy and validation must be documented.
- If excluded, document that chain terminates before the missing deposition residue rather than calling it complete.

## 6. Charge assignment, atom typing and PDBQT validation

### Evidence

- Conversion audit found no matched atom/occupancy/identity losses for the checked PDB route.
- PDB fixed-column limitations remain and metadata is not fully preserved.
- No receptor PDBQT has been generated or validated here.
- Meeko 0.8.0 receptor tooling is not a complete repair/protonation workflow.
- No complete modern PDB2PQR/PROPKA/Reduce/OpenMM stack was established.

### Recommendation

Only after a documented structure/preparation scope:

- Verify chain/residue/atom-name/element preservation.
- Choose and record a charge model.
- Validate protonation and formal charges.
- Check AutoDock atom typing, including nonstandard residues/ligands/waters.
- Validate PDBQT atom coverage, duplicate atoms, charge balance and fixed-column fields.
- Reconcile alternate-location policy.
- Add receptor PDBQT provenance and checksums.
- Validate that receptor PDBQT can be parsed and that intended components/omissions are exact.
- PDBQT parsing success is necessary but not sufficient for scientific validity.

## 7. Final go/no-go

**NO-GO** for final IL1B receptor preparation.

The available evidence supports:

- coordinate extraction;
- chain A/B and T9C inventory;
- checked PDB conversion;
- cross-chain coordinate proximity;
- missing terminal SER153 metadata;
- no alternate locations in the checked source;
- no explicit atom zero occupancy.

It does not establish:

- biological dimer assembly;
- density-supported water roles;
- protonation/charge correctness;
- missing-terminal handling;
- receptor PDBQT scientific suitability;
- absence of receptor-specific preparation errors.

### Readiness gates

1. Biological dimer or monomer scope supported and documented.
2. T9C reference and receptor removal policy documented.
3. Per-water density/interaction and retention/removal decision documented.
4. Protonation/charge/hydrogen workflow established and validated.
5. SER153 treatment documented.
6. Receptor PDBQT atom typing/charge/fixed-field validation completed.
7. Independent receptor review against primary density/map evidence.
