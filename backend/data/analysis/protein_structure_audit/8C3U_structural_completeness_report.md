# 8C3U (IL1B) structural completeness assessment

**Read-only; observed facts and template inferences are separated below.**

No structure was modified, receptor prepared or docking performed.

## Evidence basis

- Original mmCIF: `C:\Users\ponna\Desktop\3-1 project\IVDD\discdocknet\backend\data\raw\protein_structures\8C3U.cif`
- Validated temporary PDB: `C:\Users\ponna\Desktop\3-1 project\IVDD\discdocknet\backend\data\analysis\protein_structure_audit\8C3U_conversion_validation_NON_PRODUCTION.pdb`
- Gemmi: 0.7.5
- Original mmCIF SHA-256: `9723212714780bd90680cffe3a099ea74b5cf49af925bd32d8282737726d73c2`
- Temporary PDB SHA-256: `3c86f1317195146b36676dd1380128888976da185497448cef3ba988079e93f0`

The temporary PDB is used only for corroboration. Missing residue metadata and atom/occupancy facts are assessed primarily from the original mmCIF.

## Interpretation rules

- **Observed fact:** residue/atom present in mmCIF/PDB coordinates or explicit unobserved/zero-occupancy metadata.
- **Assumption/screening inference:** side-chain comparisons use standard heavy-atom sets only as screening inferences; absence is not a deposition fact and may reflect alternate interpretation, truncation or model representation.
- Both chains A and B are included in each T9C A201/B201 neighborhood calculation to capture cross-chain contributions.

## mmCIF entity and chain mapping

- A: {'label_asym': 'A', 'entity_id': '1', 'entity_sequence_length': 153, 'scheme_rows': 153}
- B: {'label_asym': 'B', 'entity_id': '1', 'entity_sequence_length': 153, 'scheme_rows': 153}
- Unobserved-record author/label mapping is validated against `_struct_asym` and `_pdbx_poly_seq_scheme`.

## Alternate-location inventory

- Alternate-location atom records: 0
- No alternate-location atoms found.
- Missing backbone atoms are reported only as absent from observed-coordinate residues (not inferred from sequence templates).
- Missing/unobserved residues have no coordinates, so proximity to T9C cannot be calculated.

## Deposited sequence versus observed residues

- Deposited polymer sequence length: 153

### Chain A
- Observed polymer residues: 152
- Deposited minus observed: 1
- Unobserved-residue metadata: SER author chain A / label asym A / residue 153
- Explicit zero-occupancy atom records: none
### Chain B
- Observed polymer residues: 152
- Deposited minus observed: 1
- Unobserved-residue metadata: SER author chain B / label asym B / residue 153
- Explicit zero-occupancy atom records: none

## Missing backbone atoms in observed residues

### Chain A
- None observed for N, CA, C and O among the assessed residues.
### Chain B
- None observed for N, CA, C and O among the assessed residues.

## Missing side-chain atoms in observed residues (standard-template screening inference only)

### Chain A
- No standard heavy side-chain atoms inferred missing.
### Chain B
- No standard heavy side-chain atoms inferred missing.

## T9C A201 neighborhood completeness

### Within 5.0 Å
- Nearby residues: A:VAL3 (3.913 Å); A:SER45 (3.586 Å); A:PHE46 (3.789 Å); A:VAL47 (3.565 Å); A:GLU50 (2.944 Å); A:LYS55 (4.646 Å); A:PRO57 (3.706 Å); A:VAL58 (4.378 Å); A:ALA59 (4.329 Å); A:PRO91 (4.666 Å); A:LYS92 (3.698 Å); A:LYS93 (2.774 Å); A:LYS94 (3.402 Å); A:MET95 (2.499 Å); A:GLU96 (4.609 Å); A:LYS97 (2.795 Å); A:VAL100 (3.756 Å); A:ASN102 (2.872 Å); A:ALA115 (3.601 Å); B:MET20 (3.444 Å); B:SER21 (3.535 Å); B:GLY22 (2.844 Å); B:PRO23 (3.433 Å); B:LYS63 (2.768 Å)
- Incomplete residues among nearby residues: none
### Within 8.0 Å
- Nearby residues: A:ALA1 (6.374 Å); A:PRO2 (7.078 Å); A:VAL3 (3.913 Å); A:ARG4 (5.784 Å); A:SER5 (6.661 Å); A:MET44 (6.642 Å); A:SER45 (3.586 Å); A:PHE46 (3.789 Å); A:VAL47 (3.565 Å); A:GLN48 (7.305 Å); A:GLU50 (2.944 Å); A:ASN53 (7.212 Å); A:LYS55 (4.646 Å); A:ILE56 (6.235 Å); A:PRO57 (3.706 Å); A:VAL58 (4.378 Å); A:ALA59 (4.329 Å); A:LEU60 (7.347 Å); A:TYR68 (6.873 Å); A:TYR90 (7.881 Å); A:PRO91 (4.666 Å); A:LYS92 (3.698 Å); A:LYS93 (2.774 Å); A:LYS94 (3.402 Å); A:MET95 (2.499 Å); A:GLU96 (4.609 Å); A:LYS97 (2.795 Å); A:ARG98 (6.374 Å); A:PHE99 (6.538 Å); A:VAL100 (3.756 Å); A:PHE101 (6.11 Å); A:ASN102 (2.872 Å); A:ILE104 (7.83 Å); A:GLU113 (6.546 Å); A:SER114 (6.375 Å); A:ALA115 (3.601 Å); A:GLN116 (6.356 Å); A:PHE117 (7.877 Å); A:PRO118 (6.065 Å); B:VAL19 (6.004 Å); B:MET20 (3.444 Å); B:SER21 (3.535 Å); B:GLY22 (2.844 Å); B:PRO23 (3.433 Å); B:TYR24 (5.874 Å); B:GLU25 (6.344 Å); B:LEU26 (7.979 Å); B:LYS27 (7.666 Å); B:GLN38 (6.682 Å); B:VAL40 (7.254 Å); B:LEU62 (7.339 Å); B:LYS63 (2.768 Å); B:LEU67 (5.889 Å); B:LEU82 (7.231 Å)
- Incomplete residues among nearby residues: none

## T9C B201 neighborhood completeness

### Within 5.0 Å
- Nearby residues: B:VAL3 (3.944 Å); B:SER45 (3.619 Å); B:PHE46 (3.757 Å); B:VAL47 (3.539 Å); B:GLU50 (2.945 Å); B:PRO57 (3.717 Å); B:VAL58 (4.381 Å); B:ALA59 (4.386 Å); B:PRO91 (4.608 Å); B:LYS92 (3.68 Å); B:LYS93 (2.768 Å); B:LYS94 (3.413 Å); B:MET95 (2.511 Å); B:GLU96 (4.622 Å); B:LYS97 (2.78 Å); B:VAL100 (3.775 Å); B:ASN102 (2.826 Å); B:ALA115 (3.591 Å)
- Incomplete residues among nearby residues: none
### Within 8.0 Å
- Nearby residues: B:ALA1 (7.274 Å); B:PRO2 (7.55 Å); B:VAL3 (3.944 Å); B:ARG4 (5.609 Å); B:SER5 (6.653 Å); B:MET44 (6.634 Å); B:SER45 (3.619 Å); B:PHE46 (3.757 Å); B:VAL47 (3.539 Å); B:GLN48 (7.255 Å); B:GLU50 (2.945 Å); B:ASN53 (7.183 Å); B:LYS55 (5.332 Å); B:ILE56 (6.242 Å); B:PRO57 (3.717 Å); B:VAL58 (4.381 Å); B:ALA59 (4.386 Å); B:LEU60 (7.426 Å); B:TYR68 (6.932 Å); B:TYR90 (7.821 Å); B:PRO91 (4.608 Å); B:LYS92 (3.68 Å); B:LYS93 (2.768 Å); B:LYS94 (3.413 Å); B:MET95 (2.511 Å); B:GLU96 (4.622 Å); B:LYS97 (2.78 Å); B:ARG98 (6.411 Å); B:PHE99 (6.534 Å); B:VAL100 (3.775 Å); B:PHE101 (6.081 Å); B:ASN102 (2.826 Å); B:ILE104 (7.671 Å); B:GLU113 (6.457 Å); B:SER114 (6.338 Å); B:ALA115 (3.591 Å); B:GLN116 (6.341 Å); B:PHE117 (7.856 Å); B:PRO118 (6.116 Å)
- Incomplete residues among nearby residues: none

## Missing residues near binding sites

- Chain A: missing residue metadata [{'author_chain': 'A', 'residue_name': 'SER', 'residue_number': 153, 'insertion_code': '?', 'occupancy_flag': '1', 'label_asym_id': 'A', 'entity_id': '1', 'label_seq_id': '153'}]; coordinate proximity is not assessable for residues with no coordinates.
- Chain B: missing residue metadata [{'author_chain': 'B', 'residue_name': 'SER', 'residue_number': 153, 'insertion_code': '?', 'occupancy_flag': '1', 'label_asym_id': 'B', 'entity_id': '1', 'label_seq_id': '153'}]; coordinate proximity is not assessable for residues with no coordinates.

## Site completeness comparability

- A incomplete-residue count: 0
- B incomplete-residue count: 0
- 5 Å neighborhood overlap: 18
- 5 Å A-only: ['GLY22', 'LYS55', 'LYS63', 'MET20', 'PRO23', 'SER21']
- 5 Å B-only: []
- 8 Å neighborhood overlap: 39
- 8 Å A-only: ['GLN38', 'GLU25', 'GLY22', 'LEU26', 'LEU62', 'LEU67', 'LEU82', 'LYS27', 'LYS63', 'MET20', 'PRO23', 'SER21', 'TYR24', 'VAL19', 'VAL40']
- 8 Å B-only: []
- Limited cautious assessment: This is a limited comparison of observed residue identities/counts and neighborhood lists; it does not establish equivalent density, occupancies, local conformations or scientific completeness.

## Temporary PDB corroboration

- Polymer residue counts: {'A': 152, 'B': 152}
- Atom counts: {'A': 1346, 'B': 1350}
- Waters: {'A': 99, 'B': 103}
- T9C: {'A201': 1, 'B201': 1}
