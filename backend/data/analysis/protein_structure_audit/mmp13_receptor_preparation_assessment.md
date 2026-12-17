# MMP13 2OW9 receptor-preparation assessment

Read-only assessment. No files were modified.

## Evidence basis

- Raw source: `backend/data/raw/protein_structures/2OW9.cif`
- Existing coordinate audit: `backend/data/analysis/protein_structure_audit/protein_structure_audit.json`
- Binding-site classification: `backend/data/analysis/protein_structure_audit/mmp13_2ow9_binding_site_classification.md`
- Existing artifacts:
  - `backend/data/prepared/MMP13_chainA.pdbqt`
  - `backend/data/prepared/MMP13_chainA_protein_only.pdb`
  - `backend/data/prepared/Curcumin_MMP13_SP6_poses.pdbqt`
  - `backend/data/raw/MMP13_2OW9.pdb`

The docking pose file is unrelated to SP6; it is labeled/contains curcumin poses and is used here only as evidence of existing workflow artifacts, not as an SP6 ligand reference.

## 1. Protein-residue preservation

### Verified observations

- Raw 2OW9 chain A has 167 Gemmi-observed polymer residues; chain B has 166.
- Existing `MMP13_chainA.pdbqt` and `MMP13_chainA_protein_only.pdb` contain chain A protein coordinates beginning at residue 83 and ending at residue 249 in the inspected artifacts.
- The raw chain-A SP6-pocket neighborhood includes Thr224, Thr226, Phe220, Leu218, Lys228, His201/230, Met232 and nearby residues. These residues are present in the existing protein-only chain-A PDB/PDBQT and are structurally relevant to the SP6 environment.
- Raw catalytic-zinc-coordinating His201, His205 and His211 are present in the chain-A protein coordinates.
- Raw second-zinc environment residues His151, Asp153, His166 and His179 are present in the chain-A protein coordinates.
- Raw SP6-nearest residues such as Thr224/226 and Met232 are present.

### Assessment

The existing chain-A protein artifacts appear to preserve the protein backbone and side-chain atoms needed for the presently described SP6 pocket neighborhood, to the extent inspected. This should not be interpreted as proof that every missing or alternate atom is acceptable.

## 2. Metals retained or omitted

### Verified observations

- Raw 2OW9 mmCIF contains:
  - Catalytic and structural zincs:
    - Chain A ZN 601 (catalytic candidate) and ZN 602 (structural candidate).
    - Chain B ZN 606 and ZN 607.
  - Calcium:
    - Chain A CA 603/604/605.
    - Chain B CA 608/609/610/611.
- Existing `MMP13_chainA.pdbqt` and `MMP13_chainA_protein_only.pdb` contain no ZN HETATM records.
- A text search for calcium cannot be treated solely as an ion count because “CA” is also the alpha-carbon atom name. The PDB-protein-only artifacts contain many C-alpha protein atoms, but no reliable calcium-ion inventory should be inferred from a plain-text `CA` search alone.
- Raw PDB/mmCIF HETATM category should be used to distinguish calcium ions from protein C-alpha atoms.
- The MMP13 PDBQT/PDB artifacts were visually/atom-record-inspected as protein-only; no zinc/SP6/HAE/water records were found.

### Assumption/requirement

For receptor preparation, calcium omission cannot be confirmed from filename/content alone without a category-aware ion inventory. The artifacts appear to be protein-only and do not contain explicit Zn. Their calcium status requires category-aware reinspection of the PDB/PDBQT records. The currently observed PDB/PDBQT records do not show explicit standalone calcium HETATMs in a way distinguishable by simple text checks.

## 3. HAE, SP6, waters and heteroatoms

### Verified observations

- Existing `MMP13_chainA.pdbqt` and `MMP13_chainA_protein_only.pdb`: no SP6, HAE, ZN or HOH records detected.
- Raw 2OW9: SP6 A/B 501, HAE A/B 502, sulfate and waters are present.
- The SP6 pose file `Curcumin_MMP13_SP6_poses.pdbqt` is curcumin pose output, not SP6 coordinates.
- The existing MMP13 receptor PDBQT/PDB is therefore not a holo 2OW9 representation.

### Interpretation

The chain-A protein preparation appears to have removed/omitted nonprotein components, which is consistent with a protein-only receptor, but this was not documented with a preparation manifest in the inspected artifacts. It should not be called a validated receptor-preparation decision.

## 4. Missing atoms/residues that could affect SP6 pocket

### Verified raw and audit observations

- Raw REMARK 465/PDB metadata identifies missing residues:
  - Chain A MET80, ALA81, SER80/SER82? The exact PDB REMARK formatting requires reconciliation. The deposited raw PDB header lists MET80, ALA81, SER80/SER82; the existing audit reports 7 metadata records overall.
  - Chain B MET80, ALA81, SER82 and ASP249 in the legacy PDB REMARK text.
- Existing chain-A PDB/PDBQT starts at residue 83, so residues 80–82 are absent as expected from the missing-region/chain numbering.
- Chain-A ASP249 is present in the prepared artifact, although raw PDB REMARK 465 lists it missing for chain B only.
- Relevant SP6 residues 217–232 are observed and modeled, so no directly identified missing residue is within the reported closest-SP6 neighborhood.

### Alternate conformations

- Raw 2OW9/audit reports alternate/partial occupancy concerns, including MET232 in chain A/B and Lys91.
- MET232 is in the SP6 nearby-residue neighborhood. The raw mmCIF has alternate/partial MET232 atoms in at least one chain and should be reconciled for pocket integrity.
- Many alternate conformations in 2OW9 should not automatically be treated as missing atoms; alternate conformers and occupancies require explicit policy.

### Missing atoms

- No coordinate audit evidence was found that an atom essential to the listed SP6 pocket residues is absent. Specific atoms in listed pocket residues should still be validated residue-by-residue.
- Missing terminal/internal residues unrelated to the SP6 neighborhood may not directly affect SP6, but the exact raw/audit reconciliation is incomplete.

## 5. Suitability and rebuild decision

### Assessment

**The existing MMP13_chainA.pdbqt is not scientifically suitable as a complete holo/metal-aware 2OW9 receptor without further documented preparation.**

It may be usable only as a protein-only starting coordinate source if the project explicitly decides to:

- model an SP6-adjacent pocket;
- omit catalytic and structural zinc;
- omit calcium and other heteroatoms;
- accept the resulting limitations.

However, this should be treated as a distinct protein-only model, not as a complete reproduction of 2OW9.

**Rebuild/reprepare from raw 2OW9 is the safer choice** for any metal-aware MMP13 model. A rebuild would need explicit decisions for:

1. chain A or B;
2. catalytic/structural zinc retention;
3. calcium retention;
4. HAE/SP6 retention;
5. waters and sulfate;
6. missing residues;
7. alternate conformers;
8. hydrogen/charge/protonation and metal parameterization.

No receptor-preparation change is made here.

## 6. Metal-related chemical preparation requirements

### Catalytic zinc

- ZN 601 A / ZN 606 B should be retained for an active catalytic-zinc model.
- Deposited coordination candidates:
  - His201 NE2
  - His205 NE2
  - His211 NE2
  - HAE 502/other zinc ligand/water environment
- Any receptor preparation must assign Zn charge/coordination consistently and not rely on generic force-field atom typing alone.
- Current protein-only PDBQT has omitted zinc, so catalytic-zinc geometry cannot be represented.

### Structural zinc

- ZN 602 A / ZN 607 B should be evaluated for retention.
- Deposited coordination candidates:
  - His151 NE2
  - Asp153 OD2
  - His166 NE2
  - His179 ND1
- If retained, the zinc and coordinating protonation/charge states need explicit handling.

### Calcium

- Raw 2OW9 deposits calcium ions in both chains.
- Calcium roles, including structural calcium and possible chain-specific/remote ions, require exact mmCIF category-aware mapping.
- Generic receptor-preparation tools may omit or mishandle ions unless explicitly configured.
- Retention policy should distinguish fold/structural calcium from crystallization or nonspecific ions.

### HAE

- HAE has explicit deposited metal contacts to catalytic zinc.
- It should not be confused with SP6.
- If modeling catalytic-zinc/HAE chemistry, HAE identity and atom names/protonation require explicit definition.
- If HAE is removed, catalytic-zinc coordination should be completed/reconciled rather than left chemically undercoordinated.

### SP6

- SP6 is not deposited as directly zinc-coordinated; its exact pocket should not be assigned solely from 5 Å proximity.
- It should be retained separately in a ligand/reference treatment if analyzing the SP6 pocket.
- SP6 heavy-atom centroid is in chain A around (52.703, 9.864, 10.668), matching the existing DiscDockNet center in the frontend, but this does not validate the protein-only PDBQT or metal model.

### Waters

- Raw waters may be catalytic/structural or incidental.
- Any retention should be evidence-based; indiscriminate removal or inclusion is not automatically scientifically neutral.

## Verified observations versus assumptions

### Verified

- Existing MMP13 chain-A PDB/PDBQT is protein-only in the inspected atom inventory.
- No ZN, SP6, HAE or HOH records were detected.
- Raw 2OW9 contains ZN, Ca, SP6, HAE and waters.
- Pocket-residue coordinates relevant to SP6 and zinc environments are present in existing chain-A protein artifacts.
- Raw 2OW9 missing-residue metadata requires reconciliation.

### Assumption or unresolved

- Exact calcium ion retention status in existing prepared files cannot be conclusively established by a plain-text scan; category-aware PDB/mmCIF interpretation is required.
- Whether a missing atom or residue is scientifically important requires residue-level receptor and pocket validation.
- The exact preparation provenance and intended receptor design are not established from the available files.
- Generic PDBQT protein-only handling may not be chemically adequate for zinc and calcium.

## Final preparation decision

**Existing MMP13_chainA.pdbqt: rebuild/reprepare from raw 2OW9 for any metal-aware or holo-pocket workflow.**

It is potentially useful as a protein-coordinate starting artifact, but not as a complete receptor for the SP6 environment if catalytic/structural metals and cofactors are scientifically relevant.
