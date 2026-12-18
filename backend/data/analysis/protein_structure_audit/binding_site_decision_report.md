# Read-only binding-site decision report

Audit date: 2026-12-18

Project scope: `backend/data/analysis/protein_structure_audit/`

This report is a preparation-decision aid, not a receptor-validation record and not docking guidance. Ligand coordinates and neighborhoods were extracted read-only from the acquired mmCIF structures. No molecular structure or ligand file was modified and no docking was performed. Ligand centroids below are unweighted heavy-atom centroids (all deposited ligand atoms; no element/hydrogen filtering). A neighborhood is a coordinate proximity result, not evidence of an interaction or coordination bond.

Box convention: the preliminary center is the ligand centroid. XYZ bounds are the minimum and maximum ligand-atom coordinates. Dimensions are bounding-box span plus 12 Å (6 Å padding on each side). Values are rounded to three decimals. The five target dimensions below have been checked against this formula.

## Source basis

- `protein_structure_audit.json`
- `target_by_target_audit.md`
- `mmp13_2ow9_binding_site_classification.md`
- `mmp13_receptor_preparation_assessment.md`
- `receptor_preparation_software_audit.md`

The software audit establishes that the environment has no complete modern metal-aware receptor-preparation stack. Gemmi 0.7.5 is available for coordinate/structure inspection; PDBFixer, PDB2PQR/PROPKA, OpenMM and other requested tools are unavailable or incomplete for this workflow. Coordinate extraction or proximity reporting therefore does not establish receptor readiness.

## Summary table

| Target | PDB / ligand | Decision | Principal gating issue |
|---|---|---|---|
| IKBKB | 4KIK / KSA chain A residue 800 | **Requires additional review** | Kinase-pocket/dimer and chain-interface interpretation; chain A/B context |
| IL1B | 8C3U / T9C chain A residue 201 | **Requires additional review** | Chain B contributions, homodimer context and pocket/water policy |
| MMP13 | 2OW9 / SP6 chain A residue 501 | **Blocked** | Metals/cofactors/HAE/waters and alternate conformations require explicit reconciliation; no complete preparation stack |
| NLRP3 | 9IHN / A1I4G chain A residue 1103 | **Blocked** | 3.06 Å cryo-EM model support, missing local density/map validation and ADP/Mg/cofactor-policy decisions |
| SIRT1 | 4ZZI / 4TQ chain A residue 701 | **Requires additional review** | Allosteric-site identity and 4I5I catalytic/NAD comparator; 1NS/Zn/companion-component role |

## 1. IKBKB - 4KIK / KSA

**Reference ligand:** chain A residue 800 (35 atoms).

- **Centroid:** (48.383, 30.057, -56.809)
- **XYZ bounds:** X 44.787–52.090; Y 26.546–33.406; Z -61.815 to -52.084
- **Preliminary docking-box center:** (48.383, 30.057, -56.809)
- **Preliminary dimensions:** 19.303 × 18.860 × 21.731 Å (X × Y × Z)

The 5 Å protein neighborhood in chain A includes LEU21, GLY22, THR23, VAL29, ALA42, LYS44, GLU61, VAL74, MET96, GLU97, TYR98, CYS99, GLY102, ASP103, GLU149, ASN150, VAL152, ILE165 and ASP166. No crystallographic component other than the ligand itself is within 5 Å in this extraction; nearby water inventory should be reconciled against the full coordinate set and a receptor-preparation policy.

**Biological assembly / additional chains:** 4KIK is an asymmetric IKKβ dimer with chains A and B. Chain B KSA is residue 700. The extracted chain-A ligand is about 80 Å from chain-B KSA, so chain B should not be assumed to be part of the chain-A pocket from ligand-ligand distance alone. KSA itself is only in chain A/B coordinate records, and dimer/interface residues could matter for kinase conformation or pocket stability. Retain chain A/B for dimer-context review unless a documented monomer preparation is justified; do not silently drop chain B.

**Kinase-pocket and dimer context:** This is a kinase-pocket/dimer-context decision. Pockets on the two chains and exact dimer-interface distances should be compared, including KSA A800 versus KSA B700 and residues around the A-chain pocket. The 4KIK audit reports A (619) and B (650) modeled polymer residues and sequence/missing-residue metadata requiring reconciliation.

**Waters/metals/cofactors/alternate conformations:** No deposited metal is reported. Waters and alternate/partial-occupancy records require residue/atom-level review. No cofactor is identified in the supplied audit.

**Scientific uncertainties and validation:** Missing residue metadata, chain numbering/entity boundaries, dimer relevance, protonation and possible alternate conformers require validation against electron density or other primary map support. The current coordinate inventory and proximity list are insufficient to call the kinase pocket validated.

**Decision:** **Requires additional review**; not blocked solely by extraction, but not ready for final receptor preparation until dimer/chain and pocket policy are resolved.

## 2. IL1B - 8C3U / T9C

**Reference ligand:** chain A residue 201 (35 atoms).

- **Centroid:** (-18.083, -5.039, -41.894)
- **XYZ bounds:** X -21.673 to -12.017; Y -10.491 to -0.902; Z -47.365 to -38.411
- **Preliminary docking-box center:** (-18.083, -5.039, -41.894)
- **Preliminary dimensions:** 21.656 × 21.589 × 20.954 Å (X × Y × Z)

The 5 Å chain-A protein neighborhood includes VAL3, SER45, PHE46, VAL47, GLU50, LYS55, PRO57, VAL58, ALA59, PRO91, LYS92, LYS93, LYS94, MET95, GLU96, LYS97, VAL100, ASN102 and ALA115.

**Chain B contribution (explicit):** The deposited coordinate model contains chains A and B, and chain-B residues MET20, SER21, GLY22, PRO23 and LYS63 are within 5 Å of the extracted chain-A T9C ligand. Chain-B waters 314 and 324 are also within 5 Å (4.79 and 4.25 Å). This cross-chain spatial proximity may influence the local structural environment, but it does not establish a biological homodimer: the inspected assembly metadata does not establish a biological homodimer, and biological assembly context requires independent verification. Do not infer a biological dimer solely from asymmetric-unit chain proximity. These observations make chain-B contributions scientifically relevant and require explicit dimer/pocket analysis rather than preparation of a chain-A-only receptor by default.

Other 5 Å crystallographic components include chain-A waters 314, 315, 323, 327, 339, 345, 366, 379 and 387 and chain-B waters 314 and 324; the nearest listed residues and waters should be reconciled from the coordinate file. No deposited metal or cofactor is reported.

**Biological assembly / additional chains:** Retain A/B for dimer-interface and cross-chain-pocket review. A monomer should be selected only with a documented reason and after confirming that its pocket remains representative.

**Waters/metals/cofactors/alternate conformations:** Many waters are observed. None is automatically retained or removed. No metal/cofactor is reported in the audit. Alternate conformations and occupancy require review.

**Scientific uncertainties and validation:** The 5 Å neighborhood is not an interaction map. Chain-B cross-contributions, exact T9C placement, waters, missing residues and dimer relevance need validation. The two T9C instances (A201 and B201) should not be merged without chain/residue provenance.

**Decision:** **Requires additional review**; coordinate extraction alone is insufficient for receptor preparation.

## 3. MMP13 - 2OW9 / SP6

**Reference ligand:** chain A residue 501 (28 atoms).

- **Centroid:** (52.703, 9.864, 10.668)
- **XYZ bounds:** X 46.870–57.524; Y 6.938–12.097; Z 6.031–16.528
- **Preliminary docking-box center:** (52.703, 9.864, 10.668)
- **Preliminary dimensions:** 22.654 × 17.159 × 22.497 Å (X × Y × Z)

The 5 Å chain-A protein neighborhood includes LYS119, LEU164, ASN194, PHE196, LEU197, VAL198, HIS201, GLY216, ALA217, LEU218, MET219, PHE220, PRO221, ILE222, TYR223, THR224, TYR225, THR226, GLY227, LYS228, SER229, HIS230, PHE231, MET232 and PRO234.

**Important crystallographic components:** HAE 502 is about 5.74 Å from the SP6 atom set and should not be treated as within the nominal 5 Å neighborhood. Candidate catalytic ZN 601 is about 5.59 Å away and should be assessed from the full coordination shell rather than proximity alone. Structural ZN 602 is farther (about 15.15 Å) in this simple atom-set calculation. Deposited calcium ions and the full HAE/SP6/zinc chemistry must be mapped by chain and coordination.

Several waters are within 5 Å of SP6, including 705, 709, 712, 751, 801, 813, 822, 836, 873, 890 and 915. HAE, sulfate and additional waters are not automatically equivalent to pocket occupants.

**Metals and cofactors (explicit):**

- Candidate catalytic zinc: ZN 601 chain A / ZN 606 chain B; deposited coordination candidates include HIS201, HIS205, HIS211 and HAE 502.
- Candidate structural zinc: ZN 602 chain A / ZN 607 chain B; deposited coordination candidates include HIS151, ASP153, HIS166 and HIS179.
- Calcium: chain A CA 603/604/605 and chain B CA 608/609/610/611 are deposited; roles and chain-specific relevance require mapping.
- HAE: distinct deposited component associated with catalytic-zinc chemistry; it must not be confused with SP6.
- SP6: chain A/B 501, to be retained separately as reference ligand if the SP6 pocket is being analyzed.

**Alternate conformations:** MET232 in the SP6 neighborhood is of particular concern. Alternate/partial-occupancy records, including MET232 and Lys91, require atom/residue-level reconciliation. Alternate conformers must be selected explicitly and occupancies not silently averaged or discarded.

**Biological assembly / additional chains:** 2OW9 has chains A and B and multiple deposited assembly records. Chain A/B SP6 and component environments should be compared. Retain additional chain(s) if a homodimer/interface or cross-chain environment is scientifically relevant; otherwise document monomer selection and do not imply that a monomer reproduces the assembly.

**Waters/metals/cofactors/alternate conformations:** Waters may be catalytic, structural or incidental. Sulfate and HAE are deposited and need component-specific policy. Calcium, zinc charge/coordination and residue protonation require explicit handling not supplied by generic coordinate cleanup.

**Scientific uncertainties and validation:** Existing chain-A PDB/PDBQT artifacts are protein-only and omit ZN, SP6, HAE and detected HOH records. The existing MMP13 receptor/prepared artifacts do not validate the 2OW9 holo/metal-aware model. Missing residues, zinc/calcium parameterization, HAE identity, sulfate, water policy and MET232 alternate conformers remain unresolved.

**Decision:** **Blocked** for a metal-aware or complete holo receptor until preparation policy and software/parameterization are established.

## 4. NLRP3 - 9IHN / A1I4G

**Reference ligand:** chain A residue 1103 (31 atoms).

- **Centroid:** (130.621, 148.728, 197.206)
- **XYZ bounds:** X 126.374–134.725; Y 140.642–155.705; Z 194.257–199.908
- **Preliminary docking-box center:** (130.621, 148.728, 197.206)
- **Preliminary dimensions:** 20.351 × 27.063 × 17.651 Å (X × Y × Z)

The 5 Å chain-A protein neighborhood includes TYR140, TYR143, VAL144, ARG147, PHE148, MET240, LEU256, PHE257, TYR258, ILE259, HIS260, GLU263, VAL264, SER265, LEU272, LEU275, ILE276, SER278, CYS279, PHE299, GLY328, LEU331, LEU332 and VAL512.

**Cryo-EM and structural support (explicit):** 9IHN is a cryo-EM structure reported at 3.06 Å. Coordinate extraction and 5 Å proximity do not substitute for map-fit/local-density review, and 203 missing-residue metadata records make chain/model completeness and local support especially important.

**ADP/Mg/cofactor considerations (explicit):** ADP 1101 is about 13.66 Å from A1I4G in this atom-set calculation and MG 1102 is about 11.81 Å. Neither is within the 5 Å neighborhood of A1I4G. They remain important NLRP3 structural/cofactor context and should not be omitted or included without a documented receptor scope. ADP, Mg and A1I4G roles and chain/residue mapping should be reconciled; Mg coordination and ADP protonation/charge require validation.

No nonpolymer component other than A1I4G is within 5 Å in the nominal extraction; the deposited structure reports no solvent atoms. A1I4G identity is coordinate/component inventory evidence, not proof of site mechanism or map quality.

**Biological assembly / additional chains:** The deposited coordinate model is chain A only in the supplied structure; whether a biological assembly or oligomer context must be retained cannot be resolved from chain count alone and requires assembly/publication/map context. NLRP3 functional oligomerization may be relevant, but an unverified copied assembly should not be asserted here.

**Waters/metals/cofactors/alternate conformations:** No solvent atoms are deposited in this coordinate inventory. MG is present, ADP is present and A1I4G is present. Alternate conformations and local support require map/model review.

**Scientific uncertainties and validation:** 3.06 Å cryo-EM resolution, low/local density support, 203 missing-residue records, cofactor/ADP/Mg roles and A1I4G identity require primary-map and provenance validation. These are not resolved by coordinate extraction.

**Decision:** **Blocked** for receptor preparation pending cryo-EM map/local-fit review and an explicit ADP/Mg/cofactor/assembly scope.

## 5. SIRT1 - 4ZZI / 4TQ

**Reference ligand:** chain A residue 701 (36 atoms).

- **Centroid:** (2.291, 51.619, -26.453)
- **XYZ bounds:** X -1.401–5.854; Y 45.674–55.499; Z -30.447 to -20.493
- **Preliminary docking-box center:** (2.291, 51.619, -26.453)
- **Preliminary dimensions:** 19.255 × 21.825 × 21.954 Å (X × Y × Z)

The 5 Å chain-A protein neighborhood includes LEU202, LEU206, THR209, ILE210, PRO211, PRO212, LEU215, THR219, GLN222, ILE223, ASN226, ILE227 and GLU230.

**Allosteric-site selection (explicit):** 4ZZI 4TQ provides coordinate context for an activator/allosteric-region pocket. It is not evidence that every activator or resveratrol structure uses one identical site. 1NS is deposited as residue 702 and is about 20.37 Å from 4TQ in this atom-set calculation; ZN 703 is about 41.12 Å away. These components should not be pulled into the 4TQ 5 Å box merely to reproduce the deposition.

**Distinct 4I5I catalytic/NAD site (explicit):** 4I5I is a separate SIRT1 structure and coordinate context for the catalytic pocket/NAD co-complex (4I5 plus NAD), not the 4ZZI 4TQ allosteric pocket. It must not be used to relabel or replace the 4ZZI allosteric-site selection. 4I5I residue maps and exact NAD/4I5 chain context require separate, cross-structure validation.

**Biological assembly / additional chains:** 4ZZI supplies chain A only in the coordinate model. Retain additional chain(s) only if the intended SIRT1 assembly/partner context is established; a monomer should not be described as an allosteric assembly without evidence.

**Waters/metals/cofactors/alternate conformations:** HOH825 is within 5 Å of 4TQ in this extraction. 1NS and ZN roles require explicit review and should not be inferred from proximity. Alternate conformations/occupancy and 21 deposited missing-residue records require reconciliation.

**Scientific uncertainties and validation:** 4TQ versus 1NS roles, allosteric-pocket boundaries, peptide/partner context and cross-structure catalytic-site distinction are unresolved. Local map/model fit and mechanism should be validated before receptor preparation.

**Decision:** **Requires additional review**; 4ZZI is useful coordinate context for the specified allosteric/activator site, but is not ready merely because 4TQ coordinates are extracted.

## Cross-cutting validation requirements

1. Verify ligand/residue identity, chain/auth numbering and alternate conformers against source coordinates and deposition metadata.
2. Reconcile missing residue metadata and coordinate residue counts.
3. Define a receptor scope (chain, assembly, waters, ions, cofactors) before preparation.
4. Review protonation, charge and metal/cofactor parameterization with an appropriate validated preparation workflow.
5. Use primary maps/density support where available, especially for 9IHN cryo-EM and alternate conformations.
6. Record all preparation decisions in a manifest; coordinate extraction or software availability does not constitute receptor validation.
