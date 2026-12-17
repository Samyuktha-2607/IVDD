# MMP13 2OW9 receptor rebuild plan

Read-only planning document. It does not modify or generate coordinate/receptor files.

## Purpose

Plan a future reconstruction of a metal-aware MMP13 2OW9 receptor. The plan is based on the raw 2OW9 mmCIF, the existing receptor-preparation assessment, and the MMP13 audit outputs.

## Evidence legend

- **Verified fact:** directly present in the mmCIF, audit JSON or inspected preparation artifact.
- **Recommended decision:** proposed workflow choice; not yet executed.
- **Unresolved:** scientific or technical issue requiring future verification.

## 1. Chain selection

### Verified facts

- 2OW9 contains MMP13 chains A and B.
- Chain-A SP6 501 heavy-atom centroid is `(52.702964, 9.864071, 10.668036)` and matches the existing DiscDockNet center at reported precision.
- Chain-A catalytic Zn 601 is ZN label asym C.
- Chain-A structural Zn 602 is ZN label asym D.
- Chain-A calcium ions are CA 603/604/605.
- Chain-A SP6 501 is label asym I.
- Chain-A HAE 502 is label asym J.
- Chain-A SP6 and B SP6 conformations have similar local geometry (audit-reported ligand superposition RMSD ~0.100 Å).
- Chain-A SP6-nearest residues include Thr224, Thr226, Phe220, Leu218, Lys228, Met232 and His201/230.

### Recommended decision

- **Retain chain A as the primary rebuild target** for consistency with the existing chain-A PDB/PDBQT and existing center.
- Justification:
  - existing project artifacts are chain A;
  - the existing center corresponds to chain-A SP6;
  - chain-A and chain-B environments are similar but not identical;
  - choosing chain A avoids mixing coordinate frames.
- Chain B can be retained as a validation/comparison copy in future work, not silently merged with chain A.

### Unresolved

- Which chain has the better local electron density/model quality for SP6 and MET232?
- Are chain-A and chain-B missing-residue/alternate-conformer profiles sufficiently equivalent?
- Should both chains be considered for reproducibility if a holo receptor is rebuilt?

## 2. MET232 alternate conformations

### Verified facts

- MET232 in chain A has alternate conformers for CG, SD and CE; both sets have occupancy 0.5 in the mmCIF.
- MET232 is near SP6 and is part of the SP6 neighborhood.
- Backbone and CB atoms are full occupancy.
- The audit JSON/PDB header should be consulted for alternate IDs and occupancies, not inferred from a broad 5 Å search.

### Recommended decision

- Preserve the A/B altloc identities during raw-coordinate review.
- Create an explicit alternate-conformer decision before receptor export:
  1. choose the conformer supported by local density/occupancy, if evidence is available;
  2. if neither conformer is clearly superior, document ambiguity rather than arbitrarily choosing;
  3. do not merge partial side-chain atoms into an artificial hybrid conformer;
  4. remove alternate records only according to a documented conformer-selection policy.
- MET232 should be considered in SP6-pocket validation because it is directly in the nearby residue list.

### Unresolved

- Which MET232 conformer is chemically/sterically compatible with SP6 and local density?
- Does either conformer have a meaningful effect on the SP6 pocket volume or scoring?
- Should the receptor be generated from both conformers as separate scientifically labeled alternatives?

## 3. Zinc and calcium identification

### mmCIF categories

Use `_atom_site`, `_struct_asym`, `_struct_conn`, `_struct_conn_type`, `_pdbx_struct_conn_angle` and `_pdbx_unobs_or_zero_occ_residues` for a future rebuild.

### Verified identity

#### Chain A

- ZN 601, label asym C: candidate catalytic zinc.
- ZN 602, label asym D: candidate structural zinc.
- CA 603, label asym E.
- CA 604, label asym F.
- CA 605, label asym G.

#### Chain B

- ZN 606, label asym K.
- ZN 607, label asym L.
- CA 608/609/610/611, label asym M/N/O/P.

### Direct coordination annotations

- ZN 601: His201 NE2, His205 NE2, His211 NE2, HAE 502 O/O2 and H2O 836 in `_struct_conn`/related deposited records.
- ZN 602: His151 NE2, Asp153 OD2, His166 NE2 and His179 ND1.
- Ca 603/604/605: deposited protein oxygen/water contacts.

Use `_struct_conn.pdbx_dist_value` and `_pdbx_struct_conn_angle` to distinguish direct deposited contacts from broad spatial proximity.

### Recommended decision

- Retain ZN 601 as catalytic for a catalytic-zinc model.
- Evaluate ZN 602 for structural retention rather than assuming it is expendable.
- Retain or exclude calcium based on a defined policy:
  - retain ions essential to deposited fold/coordination;
  - document crystallographic/incidental ions separately;
  - do not indiscriminately remove all ions solely for receptor simplification.
- Chain A should not silently borrow chain-B metal numbering or coordination.

### Unresolved

- Exact functional/structural classification of every calcium.
- Whether structural zinc 602 is required for the chosen receptor scope.
- Complete shell/charge/protonation of catalytic Zn 601 and HAE/water.

## 4. HAE, SP6, waters and sulfate

### HAE

**Verified:** HAE 502 is deposited near catalytic ZN 601 and has `_struct_conn` links to zinc in the A-chain deposited annotations.

**Recommended decisions:**

- HAE is a zinc-contacting reference/complex component, not to be conflated with SP6.
- For an SP6-pocket receptor, decide explicitly whether HAE remains, is removed, or is represented only for historical pocket context.
- If HAE is retained, preserve its identity and protonation and document its zinc coordination.
- If HAE is removed, do not leave catalytic zinc with an undocumented incomplete shell; add/retain a chemically justified water or other explicit environment only according to a documented policy.

### SP6

**Verified:** SP6 501 is deposited in chain A and B. Chain-A SP6 is not deposited with a direct SP6–zinc `_struct_conn`.

**Recommended decisions:**

- Retain SP6 in a separate ligand/reference file or layer for the pocket analysis.
- Do not include SP6 as a zinc-coordinating ligand unless future exact coordinate/evidence review contradicts current `_struct_conn`.
- If receptor and ligand are exported in later stages, preserve provenance and component identity.

### Waters

- Waters are coordinate components and may represent metal coordination, H-bond networks or crystallization solvent.
- Use `_struct_conn` and chemically reasonable distance/coordination checks to identify metal/water roles.
- Do not indiscriminately retain or remove all waters.
- Preserve only documented pocket/metal waters or remove by explicit category.

### Sulfate

- Sulfate is a deposited heteroatom and should be treated as a crystallization/non-target component unless there is explicit scientific evidence for relevance.
- Default future policy: exclude from a target receptor unless justified.
- Document if sulfate occupies or influences the selected pocket.

## 5. Metal-aware protonation, charge and parameterization

### Recommended future workflow

1. Extract chain A and all intended metal/partner components with provenance.
2. Standardize component identities and residue numbering.
3. Resolve alternate conformers and missing atoms before protonation.
4. Add hydrogens with an explicit pH and HIS protonation policy.
5. Treat histidine protonation based on zinc coordination and local environment:
   - His201/205/211 catalytic-zinc coordination;
   - His151/166/179 structural-zinc coordination;
   - His230 and SP6-neighboring His states evaluated separately.
6. Assign zinc charge/state consistently. Do not rely solely on generic element typing.
7. Assign calcium and ASP/GLU/Gly/Ser oxygen coordination environment consistently.
8. Define HAE/SP6 protonation and formal charges from chemical/component records.
9. Retain metal coordination and avoid unphysical metal–protein bond or charge representations.
10. Use software-specific metal-center templates or force-field parameterization rather than manual informal charges.

### Software considerations

- **Gemmi:** reproducible raw mmCIF parsing, chain/component extraction and alternate-location inventory.
- **OpenMM/PDBFixer or equivalent:** candidate hydrogen/structure cleanup, subject to preserved mmCIF provenance and metal handling.
- **PROPKA/PDB2PQR or equivalent:** candidate protonation/pKa/environment analysis; validate outputs against zinc-bound histidines.
- **Molecular-dynamics force fields or docking packages:** only if they support nonstandard zinc/calcium/coordination parameters in the selected workflow.
- Avoid a workflow that silently converts zinc/calcium to ordinary atoms or omits coordination shells.

## 6. Recommended preparation software and validation checks

### Recommended sequence

1. Parse raw mmCIF with Gemmi or an equivalent reproducible parser.
2. Select chain A and intended components.
3. Inventory `_atom_site`, `_struct_conn`, `_pdbx_struct_conn_angle` and missing residues.
4. Resolve MET232/other pocket alternates.
5. Apply a documented component-retention table.
6. Protonate and parameterize.
7. Validate:
   - chain/residue counts;
   - catalytic and structural zinc distances/coordination;
   - calcium contacts;
   - SP6 and HAE identities;
   - MET232 selected conformer;
   - missing residues;
   - formal charges and element types;
   - atom clashes/interpenetration;
   - preserved coordinate frame and SP6 centroid;
   - no unexpected atoms, chains or heteroatoms.
8. Generate cryptographic and provenance manifests for later outputs.

### Validation checks

- Recompute SP6 centroid and compare to existing center.
- Recompute ZN 601/SP6 minimum distance and confirm no accidental coordinate transform.
- Recompute ZN 601–His201/205/211 and ZN 602–His151/153/166/179 coordination distances.
- Compare HAE–zinc `_struct_conn` distances.
- Verify no alternate atoms remain unless explicitly retained.
- Verify calcium/metal atoms are not interpreted as protein C-alpha atoms.
- Verify no missing residue overlaps SP6 pocket or metal sites.

## 7. Future output files and provenance

The rebuild should later create, with provenance:

- raw chain-A coordinate export;
- component-retention manifest;
- alternate-conformer resolution manifest;
- missing-residue report;
- metal inventory and coordination report;
- protonation/charge report;
- software log and parameter/force-field provenance;
- final receptor coordinate file(s);
- SP6 reference ligand file(s);
- validation report;
- checksums and source mmCIF identity.

No receptor or coordinate file should be generated in this read-only milestone.

## 8. Recommended final receptor models

### A. Metal-aware SP6 reference model

- Chain A.
- Catalytic ZN 601.
- Decide on structural ZN 602 and calcium based on fold/metal policy.
- SP6 separate reference.
- HAE excluded or represented explicitly with provenance.
- Waters selected by evidence.
- MET232 conformer resolved.

### B. Fold-preserving holo model

- Chain A.
- ZN 601 and ZN 602.
- Relevant calcium ions.
- HAE/SP6 and selected waters.
- This model is more complete but may be more difficult to parameterize.

### C. Protein-only sensitivity model

- Chain A, no metals/heteroatoms.
- Used only to quantify effects of metal omission, not as the preferred scientific receptor.

## 9. Resolved and unresolved summary

### Recommended decisions

- Primary chain: A.
- MET232: explicit conformer selection, not silent merging.
- Retain/parameterize catalytic Zn 601 for catalytic models.
- Evaluate structural Zn 602 and calcium with a documented role-based policy.
- Keep HAE separate from SP6.
- Select waters/sulfate by scientific rationale.

### Unresolved scientific questions

- Which MET232 conformer is locally best supported?
- Which calcium ions are essential versus incidental?
- Is structural Zn 602 required in every fold-preserving model?
- How should HAE be represented if removed from SP6 receptor workflows?
- Which waters complete metal/protein coordination?
- What is the exact structural/pocket classification of SP6 (beyond non-zinc-binding adjacent pocket)?
- Which force field/metal parameter set is appropriate for this project?
