#!/usr/bin/env python3
"""Read-only 8C3U mmCIF-to-PDB conversion validation.

Creates temporary, explicitly non-production artifacts. It does not modify the
source mmCIF, prepare a receptor, or run docking.
"""

from __future__ import annotations

import hashlib
import math
from collections import Counter, defaultdict
from pathlib import Path

import gemmi


ROOT = Path(r"C:\Users\ponna\Desktop\3-1 project\IVDD\discdocknet")
SOURCE = ROOT / "backend" / "data" / "raw" / "protein_structures" / "8C3U.cif"
OUT_DIR = ROOT / "backend" / "data" / "analysis" / "protein_structure_audit"
PDB_OUT = OUT_DIR / "8C3U_conversion_validation_NON_PRODUCTION.pdb"
REPORT_OUT = OUT_DIR / "8C3U_conversion_validation_report.md"

COORD_TOLERANCE_A = 0.001
OCCUPANCY_TOLERANCE = 0.001
WATER_NAMES = {"HOH", "WAT", "H2O", "DOD"}


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def altloc(atom: gemmi.Atom) -> str:
    value = getattr(atom, "altloc", "")
    if value in ("\x00", ""):
        return ""
    return str(value).strip()


def element(atom: gemmi.Atom) -> str:
    return atom.element.name.strip().upper()


def residue_info(residue: gemmi.Residue) -> tuple[str, str, str]:
    return residue.name.strip(), str(residue.seqid.num), residue.seqid.icode.strip()


def atom_key(chain: str, residue: gemmi.Residue, atom: gemmi.Atom) -> tuple:
    resname, seqnum, icode = residue_info(residue)
    return (
        chain,
        resname,
        seqnum,
        icode,
        atom.name.strip(),
        element(atom),
        altloc(atom),
    )


def is_polymer(residue: gemmi.Residue) -> bool:
    return residue.entity_type == gemmi.EntityType.Polymer


def first_model(structure: gemmi.Structure):
    if len(structure) == 0:
        raise RuntimeError("Structure contains no models")
    return structure[0]


def atom_map(structure: gemmi.Structure) -> dict[tuple, gemmi.Atom]:
    result = {}
    for chain in first_model(structure):
        for residue in chain:
            for atom in residue:
                key = atom_key(chain.name, residue, atom)
                if key in result:
                    raise RuntimeError(f"Duplicate stable atom identifier: {key}")
                result[key] = atom
    return result


def chain_ids(structure: gemmi.Structure) -> list[str]:
    return [chain.name for chain in first_model(structure)]


def polymer_residue_counts(structure: gemmi.Structure) -> dict[str, int]:
    counts = Counter()
    for chain in first_model(structure):
        counts[chain.name] = sum(is_polymer(residue) for residue in chain)
    return dict(counts)


def polymer_residue_ids(structure: gemmi.Structure) -> dict[str, set[tuple[str, str, str]]]:
    residues = defaultdict(set)
    for chain in first_model(structure):
        for residue in chain:
            if is_polymer(residue):
                residues[chain.name].add(residue_info(residue))
    return dict(residues)


def nonpolymer_counts(structure: gemmi.Structure) -> dict[str, Counter]:
    counts = defaultdict(Counter)
    for chain in first_model(structure):
        for residue in chain:
            if not is_polymer(residue):
                counts[chain.name][residue.name.strip()] += 1
    return dict(counts)


def water_counts(structure: gemmi.Structure) -> dict[str, int]:
    counts = Counter()
    for chain in first_model(structure):
        counts[chain.name] = sum(
            1 for residue in chain
            if not is_polymer(residue)
            and residue.name.strip().upper() in WATER_NAMES
        )
    return dict(counts)


def ligand_presence(structure: gemmi.Structure) -> dict[str, bool]:
    found = {"T9C A201": False, "T9C B201": False}
    for chain in first_model(structure):
        for residue in chain:
            label = f"T9C {chain.name}{residue.seqid.num}{residue.seqid.icode.strip()}"
            if residue.name.strip().upper() == "T9C" and label in found:
                found[label] = True
    return found


def altloc_records(structure: gemmi.Structure) -> list[tuple]:
    records = []
    for chain in first_model(structure):
        for residue in chain:
            resname, seqnum, icode = residue_info(residue)
            for atom in residue:
                if altloc(atom):
                    records.append((
                        chain.name, resname, seqnum, icode,
                        atom.name.strip(), element(atom), altloc(atom), atom.occ,
                    ))
    return sorted(records)


def format_counter(counter: Counter) -> str:
    return ", ".join(f"{name}={count}" for name, count in sorted(counter.items())) or "none"


def rms(values: list[float]) -> float:
    return math.sqrt(sum(value * value for value in values) / len(values)) if values else 0.0


def pdb_field_checks(pdb_text: str) -> dict[str, list[str]]:
    checks = defaultdict(list)
    for line_number, line in enumerate(pdb_text.splitlines(), 1):
        if not (line.startswith("ATOM  ") or line.startswith("HETATM")):
            continue
        if len(line) < 78:
            checks["short_coordinate_record"].append(str(line_number))
            continue
        chain = line[21:22]
        resseq = line[22:26]
        icode = line[26:27]
        atom_name = line[12:16]
        element_field = line[76:78].strip()
        if len(chain) != 1:
            checks["chain_field"].append(str(line_number))
        if not reseq_numeric(resseq):
            checks["residue_number_field"].append(str(line_number))
        if len(icode) != 1:
            checks["insertion_code_field"].append(str(line_number))
        if len(atom_name) != 4:
            checks["atom_name_field"].append(str(line_number))
        if not element_field:
            checks["element_field"].append(str(line_number))
    return dict(checks)


def reseq_numeric(field: str) -> bool:
    try:
        int(field)
        return True
    except ValueError:
        return False


def detected_mmcif_metadata_categories() -> list[str]:
    block = gemmi.cif.read(str(SOURCE)).sole_block()
    prefixes = (
        "_entity.", "_entity_poly.", "_struct_asym.", "_pdbx_poly_seq_scheme.",
        "_pdbx_unobs_or_zero_occ_residues.", "_struct_conn.",
        "_atom_site_anisotrop.", "_pdbx_struct_assembly.",
        "_pdbx_struct_oper_list.", "_pdbx_struct_conn_angle.",
    )
    found = []
    for prefix in prefixes:
        try:
            block.get_mmcif_category(prefix)
            found.append(prefix)
        except Exception:
            pass
    return found


def main() -> None:
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    source_hash_before = sha256(SOURCE)
    source = gemmi.read_structure(str(SOURCE))

    pdb_text = source.make_pdb_string()
    lines = pdb_text.splitlines()
    marker = "REMARK 999 NON-PRODUCTION 8C3U mmCIF-to-PDB conversion validation; not for receptor preparation"
    if lines and lines[0].startswith("HEADER"):
        lines.insert(1, marker)
    else:
        lines.insert(0, marker)
    pdb_text = "\n".join(lines) + "\n"
    PDB_OUT.write_text(pdb_text, encoding="utf-8")

    exported = gemmi.read_structure(str(PDB_OUT))
    source_hash_after = sha256(SOURCE)
    source_atoms = atom_map(source)
    pdb_atoms = atom_map(exported)
    source_keys = set(source_atoms)
    pdb_keys = set(pdb_atoms)
    matched_keys = source_keys & pdb_keys
    source_only = sorted(source_keys - pdb_keys)
    pdb_only = sorted(pdb_keys - source_keys)

    coordinate_differences = []
    occupancy_differences = []
    per_chain_distances = defaultdict(list)
    for key in sorted(matched_keys):
        source_atom = source_atoms[key]
        pdb_atom = pdb_atoms[key]
        dx = source_atom.pos.x - pdb_atom.pos.x
        dy = source_atom.pos.y - pdb_atom.pos.y
        dz = source_atom.pos.z - pdb_atom.pos.z
        distance = math.sqrt(dx * dx + dy * dy + dz * dz)
        coordinate_differences.append((key, distance))
        occupancy_differences.append((key, abs(source_atom.occ - pdb_atom.occ)))
        per_chain_distances[key[0]].append(distance)

    coord_distances = [distance for _, distance in coordinate_differences]
    occ_differences = [difference for _, difference in occupancy_differences]
    max_coordinate_difference = max(coord_distances, default=0.0)
    max_occupancy_difference = max(occ_differences, default=0.0)
    coordinate_mismatches = sum(d > COORD_TOLERANCE_A for d in coord_distances)
    occupancy_mismatches = sum(d > OCCUPANCY_TOLERANCE for d in occ_differences)

    source_chains = chain_ids(source)
    pdb_chains = chain_ids(exported)
    source_polymer_counts = polymer_residue_counts(source)
    pdb_polymer_counts = polymer_residue_counts(exported)
    source_polymer_ids = polymer_residue_ids(source)
    pdb_polymer_ids = polymer_residue_ids(exported)
    source_nonpolymer = nonpolymer_counts(source)
    pdb_nonpolymer = nonpolymer_counts(exported)
    source_waters = water_counts(source)
    pdb_waters = water_counts(exported)
    source_ligands = ligand_presence(source)
    pdb_ligands = ligand_presence(exported)
    source_altloc = altloc_records(source)
    pdb_altloc = altloc_records(exported)
    pdb_field_issues = pdb_field_checks(pdb_text)
    metadata_categories = detected_mmcif_metadata_categories()

    inventory_pass = (
        not source_only
        and not pdb_only
        and len(source_atoms) == len(pdb_atoms)
        and len(matched_keys) == len(source_keys)
    )
    chain_pass = source_chains == pdb_chains
    polymer_pass = source_polymer_counts == pdb_polymer_counts
    polymer_identity_pass = source_polymer_ids == pdb_polymer_ids
    residue_identity_pass = chain_pass and polymer_identity_pass
    nonpolymer_pass = dict(source_nonpolymer) == dict(pdb_nonpolymer)
    ligand_pass = source_ligands == pdb_ligands
    water_pass = source_waters == pdb_waters
    altloc_pass = source_altloc == pdb_altloc
    coordinate_pass = coordinate_mismatches == 0
    occupancy_pass = occupancy_mismatches == 0

    significant_mismatch = not inventory_pass or not coordinate_pass
    identity_or_inventory_loss = (
        not chain_pass or not polymer_pass or not nonpolymer_pass
        or not ligand_pass or not water_pass or not altloc_pass
        or not polymer_identity_pass
    )
    if significant_mismatch:
        status = "FAIL"
    elif coordinate_pass and occupancy_pass and not identity_or_inventory_loss:
        status = "PASS"
    else:
        status = "PARTIAL"

    lines = [
        "# 8C3U mmCIF-to-PDB conversion validation",
        "",
        "**Status: NON-PRODUCTION temporary validation only.**",
        "",
        f"**FINAL STATUS: {status}**",
        "",
        "PASS means only that the checked coordinate/inventory criteria satisfied the",
        "stated tolerances. It does not imply receptor suitability.",
        "",
        "No receptor was prepared, no docking was performed, and the source mmCIF",
        "was not modified.",
        "",
        "## Tool and artifacts",
        "",
        f"- Gemmi version: {gemmi.__version__}",
        f"- Source: `{SOURCE}`",
        f"- Temporary PDB: `{PDB_OUT}`",
        f"- Source SHA-256 before: `{source_hash_before}`",
        f"- Source SHA-256 after: `{source_hash_after}`",
        f"- Source unchanged: {'yes' if source_hash_before == source_hash_after else 'NO'}",
        "",
        "## Explicit tolerances",
        "",
        f"- Coordinate difference tolerance: {COORD_TOLERANCE_A:.3f} Å",
        f"- Occupancy difference tolerance: {OCCUPANCY_TOLERANCE:.3f}",
        "",
        "## Inventory and identity checks",
        "",
        f"- Chain IDs source/re-read PDB: {source_chains} / {pdb_chains}",
        f"- Chain identity pass: {'yes' if chain_pass else 'NO'}",
        f"- Source atoms: {len(source_atoms)}",
        f"- Re-read PDB atoms: {len(pdb_atoms)}",
        f"- Matched atoms: {len(matched_keys)}",
        f"- Source-only atom identifiers: {len(source_only)}",
        f"- PDB-only atom identifiers: {len(pdb_only)}",
        f"- Overall atom-inventory pass: {'yes' if inventory_pass else 'NO'}",
        "",
        "Stable atom identifier:",
        "`(chain, residue name, residue number, insertion code, atom name, element, altloc)`.",
        "",
        "### Polymer residues",
        "",
        f"- Source: {dict(sorted(source_polymer_counts.items()))}",
        f"- Re-read PDB: {dict(sorted(pdb_polymer_counts.items()))}",
        f"- Pass: {'yes' if polymer_pass else 'NO'}",
        f"- Polymer residue identity pass: "
        f"{'yes' if polymer_identity_pass else 'NO'}",
        f"- Intended chain/residue identity after re-read: "
        f"{'yes' if residue_identity_pass else 'NO'}",
        "",
        "### Per-chain non-polymer residues",
        "",
        "| Chain | Source | Re-read PDB |",
        "|---|---|---|",
    ]
    for chain in sorted(set(source_nonpolymer) | set(pdb_nonpolymer)):
        lines.append(
            f"| {chain} | {format_counter(source_nonpolymer.get(chain, Counter()))} | "
            f"{format_counter(pdb_nonpolymer.get(chain, Counter()))} |"
        )
    lines += [
        f"- Per-chain non-polymer pass: {'yes' if nonpolymer_pass else 'NO'}",
        f"- T9C source: {source_ligands}",
        f"- T9C re-read PDB: {pdb_ligands}",
        f"- T9C pass: {'yes' if ligand_pass else 'NO'}",
        f"- Waters source A/B: {source_waters}",
        f"- Waters re-read PDB A/B: {pdb_waters}",
        f"- Water pass: {'yes' if water_pass else 'NO'}",
        "",
        "### Alternate locations",
        "",
        f"- Source records: {len(source_altloc)}",
        f"- Re-read PDB records: {len(pdb_altloc)}",
        f"- Alternate-location identifier/occupancy pass: {'yes' if altloc_pass else 'NO'}",
    ]
    if source_altloc:
        lines.append("- Source: " + "; ".join(str(record) for record in source_altloc))
    if pdb_altloc:
        lines.append("- Re-read PDB: " + "; ".join(str(record) for record in pdb_altloc))

    lines += [
        "",
        "## Coordinate and occupancy comparison",
        "",
        f"- Maximum matched-atom coordinate difference: {max_coordinate_difference:.6f} Å",
        f"- RMS matched-atom coordinate difference: {rms(coord_distances):.6f} Å",
        f"- Coordinate mismatches above tolerance: {coordinate_mismatches}",
        f"- Coordinate pass: {'yes' if coordinate_pass else 'NO'}",
        f"- Maximum matched-atom occupancy difference: {max_occupancy_difference:.6f}",
        f"- Occupancy mismatches above tolerance: {occupancy_mismatches}",
        f"- Occupancy pass: {'yes' if occupancy_pass else 'NO'}",
        "",
        "Per-chain RMS:",
        "",
    ]
    for chain in sorted(per_chain_distances):
        lines.append(f"- Chain {chain}: {rms(per_chain_distances[chain]):.6f} Å "
                     f"({len(per_chain_distances[chain])} matched atoms)")

    lines += ["", "## PDB field limitations"]
    if pdb_field_issues:
        for issue, examples in sorted(pdb_field_issues.items()):
            lines.append(f"- {issue}: {len(examples)} record(s); first records: {', '.join(examples[:10])}")
    else:
        lines.append("- No field-width/format issues detected by the implemented checks.")
    lines += [
        "- Chain IDs are one-character PDB fields.",
        "- Residue numbering, insertion codes, atom names and element fields were checked in exported PDB records.",
        "- PDB fixed-column formatting can truncate or normalize identifiers/names and limits coordinate precision.",
        "",
        "## Missing mmCIF metadata (separate)",
        "",
        "- Source mmCIF categories detected: " + ", ".join(metadata_categories),
        "- Entity/entity-polymer and auth/label asymmetry mappings are not fully represented in PDB.",
        "- Assembly/operator and unobserved-residue metadata are not losslessly represented.",
        "- `_struct_conn` and deposition-specific relationships are not carried as general PDB records.",
        "- Anisotropic data/categories, formal provenance and detailed mmCIF category semantics may be lost.",
        "",
        "## Status rationale",
        "",
        f"- Overall atom inventory: {'pass' if inventory_pass else 'FAIL'}",
        f"- Coordinate preservation: {'pass' if coordinate_pass else 'FAIL'}",
        f"- Identity/inventory/metadata inventory: {'pass' if not identity_or_inventory_loss else 'PARTIAL or FAIL'}",
        "- PASS requires checked coordinate and inventory criteria to pass; it is not receptor validation.",
        "- PARTIAL indicates coordinates passed while some inventory or metadata check was lost.",
        "- FAIL indicates significant atom identity or coordinate mismatch.",
        "",
        "## Scope",
        "",
        "This validator performs export and comparison only. It does not modify the",
        "source mmCIF, repair structures, choose scientific alternate conformers,",
        "prepare a receptor or run docking.",
        "",
    ]
    REPORT_OUT.write_text("\n".join(lines), encoding="utf-8")

    print("COMPLETE VALIDATION SUMMARY")
    print(f"Gemmi={gemmi.__version__}")
    print(f"Source SHA-256 unchanged={source_hash_before == source_hash_after}")
    print(f"Chains source/re-read={source_chains}/{pdb_chains}")
    print(f"Atoms source/PDB/matched/source-only/PDB-only="
          f"{len(source_atoms)}/{len(pdb_atoms)}/{len(matched_keys)}/"
          f"{len(source_only)}/{len(pdb_only)}")
    print(f"Atom inventory pass={inventory_pass}")
    print(f"Polymer residue pass={polymer_pass}; non-polymer pass={nonpolymer_pass}")
    print(f"T9C pass={ligand_pass}; water pass={water_pass}; altloc pass={altloc_pass}")
    print(f"Max coordinate difference={max_coordinate_difference:.6f} A "
          f"(tolerance={COORD_TOLERANCE_A:.3f})")
    print(f"Coordinate mismatches={coordinate_mismatches}; pass={coordinate_pass}")
    print(f"Max occupancy difference={max_occupancy_difference:.6f} "
          f"(tolerance={OCCUPANCY_TOLERANCE:.3f})")
    print(f"Occupancy mismatches={occupancy_mismatches}; pass={occupancy_pass}")
    print(f"PDB field issue categories={sorted(pdb_field_issues)}")
    print(f"FINAL STATUS={status}")
    print(f"Temporary PDB={PDB_OUT}")
    print(f"Report={REPORT_OUT}")


if __name__ == "__main__":
    main()
