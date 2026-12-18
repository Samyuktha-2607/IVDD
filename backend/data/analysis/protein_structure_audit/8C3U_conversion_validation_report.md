# 8C3U mmCIF-to-PDB conversion validation

**Status: NON-PRODUCTION temporary validation only.**

**FINAL STATUS: PASS**

PASS means only that the checked coordinate/inventory criteria satisfied the
stated tolerances. It does not imply receptor suitability.

No receptor was prepared, no docking was performed, and the source mmCIF
was not modified.

## Tool and artifacts

- Gemmi version: 0.7.5
- Source: `C:\Users\ponna\Desktop\3-1 project\IVDD\discdocknet\backend\data\raw\protein_structures\8C3U.cif`
- Temporary PDB: `C:\Users\ponna\Desktop\3-1 project\IVDD\discdocknet\backend\data\analysis\protein_structure_audit\8C3U_conversion_validation_NON_PRODUCTION.pdb`
- Source SHA-256 before: `9723212714780bd90680cffe3a099ea74b5cf49af925bd32d8282737726d73c2`
- Source SHA-256 after: `9723212714780bd90680cffe3a099ea74b5cf49af925bd32d8282737726d73c2`
- Source unchanged: yes

## Explicit tolerances

- Coordinate difference tolerance: 0.001 Å
- Occupancy difference tolerance: 0.001

## Inventory and identity checks

- Chain IDs source/re-read PDB: ['A', 'B'] / ['A', 'B']
- Chain identity pass: yes
- Source atoms: 2696
- Re-read PDB atoms: 2696
- Matched atoms: 2696
- Source-only atom identifiers: 0
- PDB-only atom identifiers: 0
- Overall atom-inventory pass: yes

Stable atom identifier:
`(chain, residue name, residue number, insertion code, atom name, element, altloc)`.

### Polymer residues

- Source: {'A': 152, 'B': 152}
- Re-read PDB: {'A': 152, 'B': 152}
- Pass: yes
- Polymer residue identity pass: yes
- Intended chain/residue identity after re-read: yes

### Per-chain non-polymer residues

| Chain | Source | Re-read PDB |
|---|---|---|
| A | HOH=99, T9C=1 | HOH=99, T9C=1 |
| B | HOH=103, T9C=1 | HOH=103, T9C=1 |
- Per-chain non-polymer pass: yes
- T9C source: {'T9C A201': True, 'T9C B201': True}
- T9C re-read PDB: {'T9C A201': True, 'T9C B201': True}
- T9C pass: yes
- Waters source A/B: {'A': 99, 'B': 103}
- Waters re-read PDB A/B: {'A': 99, 'B': 103}
- Water pass: yes

### Alternate locations

- Source records: 0
- Re-read PDB records: 0
- Alternate-location identifier/occupancy pass: yes

## Coordinate and occupancy comparison

- Maximum matched-atom coordinate difference: 0.000000 Å
- RMS matched-atom coordinate difference: 0.000000 Å
- Coordinate mismatches above tolerance: 0
- Coordinate pass: yes
- Maximum matched-atom occupancy difference: 0.000000
- Occupancy mismatches above tolerance: 0
- Occupancy pass: yes

Per-chain RMS:

- Chain A: 0.000000 Å (1346 matched atoms)
- Chain B: 0.000000 Å (1350 matched atoms)

## PDB field limitations
- No field-width/format issues detected by the implemented checks.
- Chain IDs are one-character PDB fields.
- Residue numbering, insertion codes, atom names and element fields were checked in exported PDB records.
- PDB fixed-column formatting can truncate or normalize identifiers/names and limits coordinate precision.

## Missing mmCIF metadata (separate)

- Source mmCIF categories detected: _entity., _entity_poly., _struct_asym., _pdbx_poly_seq_scheme., _pdbx_unobs_or_zero_occ_residues., _struct_conn., _atom_site_anisotrop., _pdbx_struct_assembly., _pdbx_struct_oper_list., _pdbx_struct_conn_angle.
- Entity/entity-polymer and auth/label asymmetry mappings are not fully represented in PDB.
- Assembly/operator and unobserved-residue metadata are not losslessly represented.
- `_struct_conn` and deposition-specific relationships are not carried as general PDB records.
- Anisotropic data/categories, formal provenance and detailed mmCIF category semantics may be lost.

## Status rationale

- Overall atom inventory: pass
- Coordinate preservation: pass
- Identity/inventory/metadata inventory: pass
- PASS requires checked coordinate and inventory criteria to pass; it is not receptor validation.
- PARTIAL indicates coordinates passed while some inventory or metadata check was lost.
- FAIL indicates significant atom identity or coordinate mismatch.

## Scope

This validator performs export and comparison only. It does not modify the
source mmCIF, repair structures, choose scientific alternate conformers,
prepare a receptor or run docking.
