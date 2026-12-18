# Remaining-target receptor-preparation feasibility assessment

**Read-only assessment.** No original structure was modified, no receptor PDBQT was generated, no docking was run, and no packages were installed.

## Scope and evidence classes

- **Deposited evidence:** raw mmCIF categories, coordinates and acquired-structure metadata.
- **Derived calculation:** centroids, bounds, neighborhoods and other calculations from existing audit work.
- **Assumption:** preparation or biological interpretation not established by the supplied evidence.
- **Unresolved:** a required item lacking sufficient evidence or tooling.

The existing binding-site decision report provides preliminary centers/bounds; coordinate extraction and 5 Å neighborhoods are proximity evidence, not interaction or pocket validation.

## Environment conclusion

The software audit and later `.venv311` inspection are not fully identical:

- Gemmi 0.7.5 is installed.
- `.venv311` contains Meeko 0.8.0 and receptor PDBQT tooling, but ProDy is absent, so the advertised `--read_with_prody` PDB/mmCIF route is unavailable.
- PDB2PQR, PROPKA, PDBFixer, OpenMM, Reduce and a complete modern receptor/repair stack were not established.
- AutoDock Vina 1.2.7 was verified directly at `C:\Vina\vina.exe --version`.

Therefore, no remaining target is assessed as realistically ready for validated docking **today**. IKBKB is the strongest candidate for a future conditional workflow once monomer/dimer, missing-residue and protonation/PDBQT decisions are established.

## 1. IKBKB — 4KIK

### Resolution and method

- **Deposited evidence:** 4KIK is X-ray diffraction, reported by acquisition metadata as 2.83 Å.
- Raw/targeted coordinate audit: chains A and B.

### Chains and assembly

- Observed chains: A 619 modeled residues and B 650.
- Deposited assembly record: PISA author-and-software-defined dimeric assembly, count 2, asym list A,B,C,D,E,F.
- Coordinate model is described as an IKKβ dimer context.
- KSA is at A800 and B700. Chain-A ligand and chain-B ligand are far in the coordinate inventory, so chain-B proximity should not be inferred from ligand-ligand distance alone.

**Assessment:** dimer/kinase context is relevant and should be reviewed. The deposited assembly is stronger evidence for a dimer than 8C3U's monomer assembly records, but exact interfaces and relevance to the selected chain-A pocket remain unresolved.

### Missing residues/atoms

- 85 chain-specific unobserved residue metadata records across A/B; these are metadata, not observed coordinates.
- Exact missing residues relevant to the KSA pocket require residue-level reconciliation.
- Binding report: no directly identified missing pocket residue is presented, but this should not be treated as complete pocket validation.

### Ligand/cofactors/metals/waters

- KSA/K-252A: A800 and B700.
- KSA and waters observed; no deposited metal reported.
- No cofactor identified in supplied audit.
- Nearby waters and alternate conformers require reconciliations before receptor use.

### Binding site

- Ligand: chain A residue 800.
- Centroid: (48.383, 30.057, -56.809).
- Bounds: X 44.787–52.090; Y 26.546–33.406; Z -61.815 to -52.084.
- Preliminary dimensions: 19.303 × 18.860 × 21.731 Å.
- 5 Å neighborhood includes LEU21, GLY22, THR23, VAL29, ALA42, LYS44, GLU61, VAL74, MET96, GLU97, TYR98, CYS99, GLY102, ASP103, GLU149, ASN150, VAL152, ILE165 and ASP166.
- Pocket support: coordinates and co-complex KSA provide **coordinate support**. Local density/map validation and exact dimer/interface relevance are unresolved.

### Protonation/charge/typing

- Need pH selection, protonation/terminal and missing-residue review, hydrogen addition, charge assignment and PDBQT atom typing.
- Nonstandard SEP may require explicit residue handling.
- No complete modern repair/protonation stack established.

### Environment

- Meeko/Gemmi coordinate/PDBQT components may be usable after a validated PDB conversion and charge/protonation policy, but ProDy is absent and direct mmCIF receptor preparation is not established.
- No established usable Vina.

**Decision: CONDITIONAL GO** only for receptor-preparation work as a future candidate, not for today's validated docking.

## 2. MMP13 — 2OW9

### Resolution and method

- **Deposited evidence:** X-ray diffraction, 1.74 Å.

### Chains and assembly

- Chains A and B observed: 167 and 166 modeled residues in the audit.
- Deposited assemblies: monomeric assembly records plus a PISA/PQS software tetrameric assembly, count 4.
- Existing project work is chain-A oriented. Chain A/B SP6 environments should be compared; chain selection must not mix coordinate frames.

**Assessment:** assembly context is unresolved. A tetrameric software-defined assembly may be context but does not establish that every chain is required for the SP6 pocket.

### Missing residues/atoms

- 7 unobserved/metadata records overall.
- MET232 alternate conformers are directly relevant to SP6; Lys91 also requires reconciliation.
- Missing residue metadata and exact missing atoms near the pocket need reconciliation.

### Ligand/cofactors/metals/waters

- SP6 A/B 501; HAE A/B 502; sulfate; waters.
- Candidate catalytic Zn 601/606 and structural Zn 602/607.
- Calcium A 603/604/605 and B 608/609/610/611.
- Existing MMP13 PDB/PDBQT artifacts are protein-only and omit ZN, SP6, HAE and detected waters.
- HAE should not be confused with SP6.

### Binding site

- SP6 A501 centroid: (52.703, 9.864, 10.668).
- Bounds: X 46.870–57.524; Y 6.938–12.097; Z 6.031–16.528.
- Preliminary dimensions: 22.654 × 17.159 × 22.497 Å.
- 5 Å neighborhood includes His201/230, Met232 and hydrophobic pocket residues.
- Coordinates support a pocket inventory, not validated metal-aware receptor chemistry or density.

### Protonation/charge/typing

- Zinc/calcium coordination, charges and residue protonation require explicit treatment.
- HAE/SP6/sulfate/water roles require component-specific parameterization.
- Generic PDBQT preparation is not sufficient for coordination shells.

### Environment

- No complete metal-aware modern preparation stack established.
- Meeko 0.8.0 is not a complete zinc/calcium coordination solution.
- No usable Vina established.

**Decision: NO-GO** for defensible metal-aware or holo receptor preparation today.

## 3. NLRP3 — 9IHN

### Resolution and method

- **Deposited evidence:** cryo-EM, 3.06 Å.

### Chains and assembly

- Coordinate model: chain A.
- 833 modeled polymer residues versus 1,036 deposited entity sequence in audit.
- Assembly record is monomeric one-chain author/software assembly.
- Functional oligomer context may be relevant but is not established by this coordinate record alone.

### Missing residues/atoms

- 203 unobserved residue metadata records.
- 203 records make completeness and local map support major concerns.
- Missing regions/local density must be reconciled with the cryo-EM map.

### Ligand/cofactors/metals/waters

- A1I4G A1103.
- ADP A1101 and Mg A1102.
- No solvent atoms deposited in the coordinate inventory.
- A1I4G is not within 5 Å of ADP/Mg in the simple extraction.

### Binding site

- A1I4G centroid: (130.621, 148.728, 197.206).
- Bounds: X 126.374–134.725; Y 140.642–155.705; Z 194.257–199.908.
- Preliminary dimensions: 20.351 × 27.063 × 17.651 Å.
- 5 Å neighborhood includes Tyr140/143/258, Phe148/257/299, His260 and other pocket residues.
- Coordinate support exists, but 3.06 Å cryo-EM local fit and map validation are not supplied.

### Protonation/charge/typing

- ADP, Mg coordination and charge/protonation require explicit review.
- A1I4G and protein residue protonation/tautomers require a validated workflow.
- Missing regions and cryo-EM density are additional blockers.

### Environment

- No complete repair/protonation/charge stack or usable Vina established.

**Decision: NO-GO** for validated receptor preparation/docking today.

## 4. SIRT1 — 4ZZI

### Resolution and method

- **Deposited evidence:** X-ray diffraction, 2.7346 Å.

### Chains and assembly

- Coordinate model: chain A.
- PISA dimeric assembly, count 2.
- The coordinate model alone may not establish whether dimer/partner context is required for the allosteric 4TQ pocket.

### Missing residues/atoms

- 21 unobserved residue metadata records.
- Exact missing residues relevant to 4TQ/1NS and allosteric pocket require reconciliation.

### Ligand/cofactors/metals/waters

- 4TQ A701 and 1NS A702.
- Zn 703.
- HOH825 is within 5 Å of 4TQ in existing extraction.
- 4I5I is a separate catalytic/NAD context and must not be used to relabel 4ZZI.

### Binding site

- 4TQ centroid: (2.291, 51.619, -26.453).
- Bounds: X -1.401–5.854; Y 45.674–55.499; Z -30.447 to -20.493.
- Preliminary dimensions: 19.255 × 21.825 × 21.954 Å.
- 5 Å neighborhood includes LEU202/206, THR209/219, ILE210/223/227, PRO211/212 and others.
- 4TQ coordinates support an allosteric-region hypothesis, but local density/model fit and 1NS role require review.

### Protonation/charge/typing

- Standard protein protonation/charge/atom typing plus 4TQ/1NS component handling.
- Zn policy should be explicit even if Zn is outside the 4TQ box.
- Missing residues and dimer context require review.

### Environment

- PDB conversion and Meeko/Gemmi components may be possible after validated PDB/protonation/charge policy.
- ProDy absent for direct mmCIF route; no complete repair stack or usable Vina established.

**Decision: CONDITIONAL GO** for future preparation work, but NO-GO for validated docking today.

## Ranked targets for today's docking work

No target is realistically validated for docking today. If “today” is interpreted as prioritization for the next preparatory phase rather than actual docking execution:

1. **IKBKB — 4KIK:** strongest relative candidate because X-ray, no reported metal/cofactor in supplied inventory and a direct co-complex KSA pocket. Main blockers: dimer/interface/missing residues/protonation and no usable Vina/preparation stack.
2. **SIRT1 — 4ZZI:** X-ray allosteric 4TQ coordinates and usable candidate pocket, but dimer, companion 1NS/Zn role, missing residues and site identity need review.
3. **MMP13 — 2OW9:** high-resolution X-ray and SP6 coordinates, but metal/cofactor/HAE/alternate/water/parameterization blockers dominate.
4. **NLRP3 — 9IHN:** coordinate support exists, but cryo-EM 3.06 Å local fit, 203 missing-residue metadata records and ADP/Mg/cofactor scope make it the least immediate.

## Remaining cross-cutting limitations

- No primary density/maps were supplied for local-fit validation.
- Assembly records are not a substitute for receptor pocket validation.
- Existing preparation software audit predates/does not fully reconcile `.venv311` Meeko findings.
- No target is ready for docking until receptor PDBQT, protonation/charge, atom typing and usable Vina are established and validated.
