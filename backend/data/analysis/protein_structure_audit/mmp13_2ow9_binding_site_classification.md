# MMP13 2OW9 binding-site classification audit

Read-only analysis of `2OW9.cif`, the existing 2OW9 audit outputs, and existing MMP13 preparation artifacts for coordinate comparison only.

## 1. Measured coordinate results

### SP6-to-catalytic-zinc minimum atom distances

| Chain | Catalytic zinc | SP6 minimum-distance atom | Distance |
|---|---|---|---|
| A | ZN 601, label asym C | C18 | 5.587 Å |
| B | ZN 606, label asym K | C18 | 5.784 Å |

These are minimum SP6 heavy-atom-to-zinc atom distances. They do not establish an absence of electrostatic influence or pocket adjacency, but they exclude a typical direct zinc-ligand contact in the deposited coordinates.

### SP6 heavy-atom centroids

SP6 has 28 heavy atoms in both chains.

| Chain | SP6 heavy-atom centroid |
|---|---|
| A | (52.702964, 9.864071, 10.668036) |
| B | (93.004429, -21.664000, 25.634321) |

The existing center `(52.702964, 9.864071, 10.668036)` is effectively identical to the chain-A SP6 heavy-atom centroid. At the precision reported in the coordinate center, the centroid difference is approximately 0.000001 Å. The center corresponds to SP6 chain A, not chain B or a separately calculated catalytic-zinc center.

The existing center was located in [Docking.tsx](/c:/Users/ponna/Desktop/3-1%20project/IVDD/discdocknet/frontend/src/pages/Docking.tsx), not in the inspected backend MMP13 PDBQT/PDB preparation artifacts. The backend MMP13 PDBQT inspected here is protein-only and does not contain SP6 or zinc atoms.

### Closest protein residues to SP6

Minimum distances below are atom-to-atom, not residue-centroid or interaction distances.

| Chain | Residues with shortest SP6 atom distances |
|---|---|
| A | Thr224 2.842 Å (SP6 O3-protein N); Met232 2.953 Å (O1-N); Thr226 3.039 Å (O2-N); Phe220 3.108 Å (C16-O); Leu218 3.133 Å (C11-O); Ala217 3.234 Å (O4-O); Lys228 3.336 Å (C15-O); Tyr225 3.385 Å (O2-CD1); His201 3.411 Å (C16-ND1); Phe231 3.450 Å; His230 3.514 Å |
| B | Thr224 2.856 Å (SP6 O3-N); Thr226 2.980 Å (O2-N); Lys228 3.023 Å (C15-O); Phe220 3.069 Å (C16-O); Met232 3.071 Å (O1-N); Leu218 3.077 Å (C11-O); Ala217 3.247 Å (O4-O); Phe231 3.377 Å; His201 3.428 Å (C12-CB); Tyr223 3.437 Å |

The two chains have broadly similar relative neighborhoods. One SP6-to-His201 distance is 3.411 Å A and 3.428 Å B, but these are not proof of a specific hydrogen bond or coordination interaction.

## 2. SP6 pocket classification

### What the coordinates support

- SP6 is ~5.6–5.8 Å from the catalytic zinc, much farther than a direct ligand-zinc coordination contact.
- SP6 is located near Thr224, Thr226, Phe220, Leu218, Lys228 and His201/230, rather than centered on the zinc atom.
- SP6 centroid-to-catalytic-zinc centroid distances are ~12.1 Å in both chains.
- SP6 has no deposited `_struct_conn` metal connection to zinc.
- HAE is ~1.98/2.55 Å (A) or 2.44/2.74 Å (B) from catalytic zinc and has explicit `_struct_conn` metal contacts.

### Classification limits

The coordinate evidence supports a **distinct non-catalytic-zinc-binding pocket or zinc-adjacent pocket**, but exact pocket/subsite names are not established:

- It is not appropriate to say SP6 directly occupies the catalytic-zinc coordination region.
- It overlaps spatially with the broader active-site/protein pocket and is near catalytic-pocket residues.
- No residue-set definition or coordinate comparison is supplied here to justify assigning S1′, S2 or substrate-cleft terminology.
- Calling it “allosteric” or an established allosteric pocket would require independent site evidence not established by this coordinate inventory.
- Calling it a substrate-binding cleft similarly requires a deposited/defined substrate boundary or comparative subsite analysis.

**Final coordinate-based classification:** SP6 occupies a distinct pocket/region adjacent to the broader MMP13 active-site environment and not the catalytic-zinc coordination shell, with exact subsite/allosteric classification unresolved.

**Confidence:** moderate for “not directly zinc-coordinating/zinc-adjacent”; low for exact pocket/subsite name.

## 3. SP6 versus HAE

| Component | Chain A relationship to catalytic zinc | Chain B relationship to catalytic zinc |
|---|---|---|
| SP6 501 | No `_struct_conn` zinc link; minimum SP6 atom-to-Zn 601 5.587 Å | No `_struct_conn` zinc link; minimum SP6 atom-to-Zn 606 5.784 Å |
| HAE 502 | `_struct_conn` contacts to Zn 601: A HAE O 1.984 Å, O2 2.546 Å | `_struct_conn` contacts to Zn 606: B HAE O 2.436 Å, N 2.741 Å |

Centroids:

- A SP6–HAE centroid distance: 14.133 Å; nearest atom pair: 5.739 Å (C18/O).
- B SP6–HAE centroid distance: 11.844 Å; nearest atom pair: 3.558 Å (C18/C1).
- A/B Zn–HAE centroid distance: ~2.81 Å.
- A/B Zn–SP6 centroid distance: ~12.1 Å.

HAE is a zinc-contacting hydroxamate-like ligand in the catalytic-zinc environment. SP6 is spatially separate and has no deposited direct zinc contact. Chain-B SP6/HAE centroid and nearest-atom distances are smaller than chain A, but do not by themselves indicate the same atom-level coordination relationship.

## 4. Chain A versus chain B

- SP6 501 has 28 heavy atoms in both chains and a ligand superposition RMSD of 0.100 Å after matching atom names. This indicates very similar local SP6 conformations despite different global coordinate frames.
- Relative SP6 protein neighborhoods are highly similar in residue identities and approximate distances.
- Catalytic zinc assignments are mirrored: ZN 601/606 with His201/205/211 and HAE.
- Chain-A and chain-B HAE-to-zinc atom annotations differ:
  - A HAE O/O2.
  - B HAE O/N.
- Chain-A SP6-to-zinc minimum is 5.587 Å; chain-B is 5.784 Å.
- Chain-B SP6/HAE nearest-atom and centroid relationships differ numerically from chain A.
- Missing residues and alternate conformers should be checked chain-specifically; exact chain symmetry or environment differences cannot be inferred solely from a ligand RMSD.

## 5. Deposited and published evidence

### Deposited RCSB/2OW9 evidence

- RCSB mmCIF/PDB records identify SP6 and HAE.
- RCSB/PDB binding-site records describe a binding site for SP6 A 501 and B 501.
- `_struct_conn` contains HAE–catalytic-Zn metal contacts.
- `_struct_conn` contains no SP6–Zn metal connection.
- RCSB entry and PDB coordination data identify catalytic His201/205/211 and HAE near ZN 601/606.

This supports SP6 as a non-zinc-contacting ligand in the deposited structure, but RCSB binding-site text does not by itself provide a validated pocket/subsite name.

### Original publication evidence

PubMed 17623656 (JBC 282:27781–27791) describes MMP13 inhibitors that:

- do not bind the catalytic zinc ion;
- are noncompetitive with respect to substrate binding;
- are highly selective for MMP13.

This publication-level evidence is consistent with SP6 or a related inhibitor series occupying a non-zinc-binding, noncompetitive region. It should not be interpreted as proof that the SP6 501 coordinates represent the exact same inhibitor/compound as every described inhibitor, or that a named allosteric pocket/subsite is established in 2OW9.

### Interpretation

The strongest current interpretation is that SP6 is a non-catalytic-zinc-binding inhibitor ligand in/near the active-site protein environment. The publication's noncompetitive/non-zinc-binding description is consistent with a distinct inhibitor pocket. Exact allosteric-pocket or S1′/S2 terminology remains unresolved.

## 6. Final confidence and limitations

**Final classification:** distinct non-zinc-binding SP6 pocket/region in or adjacent to the broader MMP13 active-site environment.

- **High confidence:** SP6 does not make a direct deposited zinc coordination contact; HAE does.
- **Moderate confidence:** SP6 is non-zinc-binding and near/broader-active-site-adjacent.
- **Low confidence:** exact pocket/subsite/allosteric nomenclature.

Limitations:

- No focused surface/pocket or substrate-cleft definition was used.
- No S1′/S2 residue definitions were established.
- HAE chain-A/chain-B atom annotations differ.
- SP6–protein proximity can include long-range or incidental contacts.
- The publication is not sufficient to unambiguously map its inhibitor description to SP6 501.
- Alternate conformers, missing residues and chain-specific environments require reconciliation.
- The SP6 center correspondence is exact for chain A to reported precision but should not be generalized to chain B.
