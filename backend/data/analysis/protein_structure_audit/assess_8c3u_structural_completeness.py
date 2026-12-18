#!/usr/bin/env python3
"""Read-only 8C3U structural-completeness assessment."""

from __future__ import annotations

import json
import hashlib
from collections import Counter, defaultdict
from pathlib import Path

import gemmi


ROOT = Path(r"C:\Users\ponna\Desktop\3-1 project\IVDD\discdocknet")
SOURCE = ROOT / "backend" / "data" / "raw" / "protein_structures" / "8C3U.cif"
TEMP_PDB = ROOT / "backend" / "data" / "analysis" / "protein_structure_audit" / "8C3U_conversion_validation_NON_PRODUCTION.pdb"
OUT_DIR = ROOT / "backend" / "data" / "analysis" / "protein_structure_audit"
REPORT = OUT_DIR / "8C3U_structural_completeness_report.md"
JSON_OUT = OUT_DIR / "8C3U_structural_completeness.json"

BACKBONE = {"N", "CA", "C", "O"}
STANDARD_SIDECHAIN_HEAVY = {
    "ALA": {"CB"}, "ARG": {"CB", "CG", "CD", "NE", "CZ", "NH1", "NH2"},
    "ASN": {"CB", "CG", "OD1", "ND2"}, "ASP": {"CB", "CG", "OD1", "OD2"},
    "CYS": {"CB", "SG"}, "GLN": {"CB", "CG", "CD", "OE1", "NE2"},
    "GLU": {"CB", "CG", "CD", "OE1", "OE2"}, "GLY": set(),
    "HIS": {"CB", "CG", "ND1", "CD2", "CE1", "NE2"},
    "ILE": {"CB", "CG1", "CG2", "CD1"}, "LEU": {"CB", "CG", "CD1", "CD2"},
    "LYS": {"CB", "CG", "CD", "CE", "NZ"}, "MET": {"CB", "CG", "SD", "CE"},
    "PHE": {"CB", "CG", "CD1", "CD2", "CE1", "CE2", "CZ"},
    "PRO": {"CB", "CG", "CD"}, "SER": {"CB", "OG"},
    "THR": {"CB", "OG1", "CG2"}, "TRP": {"CB", "CG", "CD1", "CD2", "NE1", "CE2", "CE3", "CZ2", "CZ3", "CH2"},
    "TYR": {"CB", "CG", "CD1", "CD2", "CE1", "CE2", "CZ", "OH"},
    "VAL": {"CB", "CG1", "CG2"},
}
WATER_NAMES = {"HOH", "WAT", "H2O", "DOD"}


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    h.update(path.read_bytes())
    return h.hexdigest()


def atom_names(residue: gemmi.Residue) -> set[str]:
    return {atom.name.strip() for atom in residue}


def residue_id(residue: gemmi.Residue) -> str:
    return f"{residue.name}{residue.seqid.num}{residue.seqid.icode.strip()}"


def first_model(structure: gemmi.Structure):
    return structure[0]


def polymer_residues(structure: gemmi.Structure, chain_name: str):
    for chain in first_model(structure):
        if chain.name == chain_name:
            return [r for r in chain if r.entity_type == gemmi.EntityType.Polymer]
    return []


def all_polymer_residues(structure: gemmi.Structure):
    return [
        (chain.name, residue)
        for chain in first_model(structure)
        for residue in chain
        if residue.entity_type == gemmi.EntityType.Polymer
    ]


def find_ligand(structure: gemmi.Structure, chain_name: str, seqnum: int, name: str = "T9C"):
    for chain in first_model(structure):
        if chain.name != chain_name:
            continue
        for residue in chain:
            if residue.name.strip().upper() == name and residue.seqid.num == seqnum:
                return residue
    return None


def residue_min_distance(residue: gemmi.Residue, ligand: gemmi.Residue) -> float:
    if not list(residue) or not list(ligand):
        return float("inf")
    return min(a.pos.dist(b.pos) for a in residue for b in ligand)


def cif_text(value) -> str:
    text = str(value).strip()
    if len(text) >= 2 and text[0] == text[-1] == ";":
        text = text[1:-1]
    return "".join(text.split())


def entity_mapping(block) -> dict:
    entity_poly = block.find_mmcif_category("_entity_poly.")
    struct_asym = block.find_mmcif_category("_struct_asym.")
    poly_scheme = block.find_mmcif_category("_pdbx_poly_seq_scheme.")

    entities = {}
    for row in entity_poly:
        entity_id = str(row[0]).strip()
        sequence = cif_text(row[4])
        entities[entity_id] = {
            "length": len(sequence),
            "sequence": sequence,
            "strand_field": str(row[6]).strip(),
        }

    label_to_entity = {}
    for row in struct_asym:
        label_to_entity[str(row[0]).strip()] = str(row[3]).strip()

    author_to_label = {}
    scheme_by_asym = defaultdict(list)
    for row in poly_scheme:
        asym = str(row[0]).strip()
        scheme_by_asym[asym].append({
            "entity_id": str(row[1]).strip(),
            "seq_id": str(row[2]).strip(),
            "auth_seq_num": str(row[6]).strip(),
            "auth_chain": str(row[9]).strip(),
        })
        author = str(row[9]).strip()
        if author:
            author_to_label[author] = asym

    chain_mapping = {}
    for author_chain in ("A", "B"):
        label = author_to_label.get(author_chain)
        entity_id = label_to_entity.get(label) if label else None
        chain_mapping[author_chain] = {
            "label_asym": label,
            "entity_id": entity_id,
            "entity_sequence_length": entities.get(entity_id, {}).get("length"),
            "scheme_rows": len(scheme_by_asym.get(label, [])),
        }
    return {
        "entities": entities,
        "label_to_entity": label_to_entity,
        "author_to_label": author_to_label,
        "scheme_by_asym": dict(scheme_by_asym),
        "chains": chain_mapping,
    }


def sequence_length(block) -> int:
    mapping = entity_mapping(block)
    lengths = {c["entity_sequence_length"] for c in mapping["chains"].values()}
    if len(lengths) != 1 or None in lengths:
        raise RuntimeError(f"Could not map A/B to one common entity sequence: {mapping['chains']}")
    return lengths.pop()


def unobserved_records(block, mapping) -> list[dict]:
    table = block.find_mmcif_category("_pdbx_unobs_or_zero_occ_residues.")
    records = []
    for row in table:
        author_chain = str(row[4]).strip()
        label_asym = str(row[8]).strip()
        expected_label = mapping["author_to_label"].get(author_chain)
        if label_asym != expected_label:
            raise RuntimeError(
                f"Unobserved record chain mapping mismatch: author={author_chain}, "
                f"label={label_asym}, expected={expected_label}"
            )
        entity_id = mapping["label_to_entity"].get(label_asym)
        if not entity_id:
            raise RuntimeError(f"No entity mapping for label asym {label_asym}")
        records.append({
            "author_chain": author_chain,
            "residue_name": str(row[5]).strip(),
            "residue_number": int(str(row[6]).strip()),
            "insertion_code": cif_text(row[7]),
            "occupancy_flag": str(row[3]).strip(),
            "label_asym_id": label_asym,
            "entity_id": entity_id,
            "label_seq_id": str(row[10]).strip(),
        })
    return records


def atom_site_zero_occupancy(block) -> list[dict]:
    table = block.find_mmcif_category("_atom_site.")
    tags = [str(tag) for tag in table.tags]
    index = {tag.split(".", 1)[-1]: i for i, tag in enumerate(tags)}
    records = []
    for row in table:
        occupancy = float(str(row[index["occupancy"]]))
        if occupancy == 0.0:
            records.append({
                "chain": str(row[index["auth_asym_id"]]).strip(),
                "residue_name": str(row[index["auth_comp_id"]]).strip(),
                "residue_number": int(str(row[index["auth_seq_id"]])),
                "insertion_code": str(row[index["pdbx_PDB_ins_code"]]).strip(),
                "atom": str(row[index["auth_atom_id"]]).strip(),
                "alternate_location": str(row[index["label_alt_id"]]).strip(),
                "occupancy": occupancy,
            })
    return records


def atom_site_alternate_locations(block) -> list[dict]:
    table = block.find_mmcif_category("_atom_site.")
    tags = [str(tag) for tag in table.tags]
    index = {tag.split(".", 1)[-1]: i for i, tag in enumerate(tags)}
    records = []
    for row in table:
        alt_id = cif_text(row[index["label_alt_id"]])
        if alt_id not in ("", ".", "?"):
            records.append({
                "author_chain": str(row[index["auth_asym_id"]]).strip(),
                "label_asym": str(row[index["label_asym_id"]]).strip(),
                "residue_name": str(row[index["auth_comp_id"]]).strip(),
                "residue_number": str(row[index["auth_seq_id"]]).strip(),
                "atom": str(row[index["auth_atom_id"]]).strip(),
                "alternate_id": alt_id,
                "occupancy": float(str(row[index["occupancy"]])),
            })
    return records


def temp_pdb_inventory(path: Path) -> dict:
    structure = gemmi.read_pdb(str(path), max_line_length=2048)
    counts = Counter()
    atoms = Counter()
    for chain in structure[0]:
        counts[chain.name] += sum(r.entity_type == gemmi.EntityType.Polymer for r in chain)
        for residue in chain:
            atoms[chain.name] += sum(1 for _ in residue)
    nonpolymer = defaultdict(Counter)
    waters = Counter()
    t9c = Counter()
    for chain in structure[0]:
        for residue in chain:
            if residue.entity_type != gemmi.EntityType.Polymer:
                nonpolymer[chain.name][residue.name.strip()] += 1
                if residue.name.strip().upper() in WATER_NAMES:
                    waters[chain.name] += 1
                if residue.name.strip().upper() == "T9C":
                    t9c[f"{chain.name}{residue.seqid.num}"] += 1
    return {
        "polymer_residue_counts": dict(counts),
        "atom_counts": dict(atoms),
        "nonpolymer": {chain: dict(counter) for chain, counter in nonpolymer.items()},
        "waters": dict(waters),
        "t9c": dict(t9c),
    }


def completeness(structure: gemmi.Structure, chain_name: str) -> dict:
    residues = polymer_residues(structure, chain_name)
    backbone_missing = []
    sidechain_missing = []
    incomplete = []
    for residue in residues:
        names = atom_names(residue)
        missing_backbone = sorted(BACKBONE - names)
        expected_sidechain = STANDARD_SIDECHAIN_HEAVY.get(residue.name.strip().upper())
        if expected_sidechain is None:
            missing_sidechain = []
            sidechain_status = "not_assessed_nonstandard_or_unknown"
        else:
            missing_sidechain = sorted(expected_sidechain - names)
            sidechain_status = "inferred_standard_template"
        if missing_backbone:
            backbone_missing.append({
                "residue": residue_id(residue),
                "missing_atoms": missing_backbone,
            })
        if missing_sidechain:
            sidechain_missing.append({
                "residue": residue_id(residue),
                "missing_atoms": missing_sidechain,
            })
        if missing_backbone or missing_sidechain:
            incomplete.append({
                "residue": residue_id(residue),
                "residue_name": residue.name.strip(),
                "residue_number": residue.seqid.num,
                "insertion_code": residue.seqid.icode.strip(),
                "missing_backbone_observed_fact": missing_backbone,
                "missing_sidechain_inferred_from_standard_template": missing_sidechain,
                "sidechain_assessment_basis": sidechain_status,
            })
    return {
        "observed_polymer_residue_count": len(residues),
        "backbone_missing_observed": backbone_missing,
        "sidechain_missing_inferred": sidechain_missing,
        "incomplete_residues": incomplete,
    }


def main() -> None:
    block = gemmi.cif.read(str(SOURCE)).sole_block()
    structure = gemmi.read_structure(str(SOURCE))
    pdb_inventory = temp_pdb_inventory(TEMP_PDB)
    mapping = entity_mapping(block)
    deposited = sequence_length(block)
    unobserved = unobserved_records(block, mapping)
    zero_atoms = atom_site_zero_occupancy(block)
    alternate_atoms = atom_site_alternate_locations(block)

    if mapping["chains"].get("A", {}).get("entity_id") != mapping["chains"].get("B", {}).get("entity_id"):
        raise RuntimeError(f"Chains A and B do not map to the same entity: {mapping['chains']}")
    if mapping["chains"].get("A", {}).get("label_asym") != "A" or mapping["chains"].get("B", {}).get("label_asym") != "B":
        raise RuntimeError(f"Expected A/B label-asym mapping not found: {mapping['chains']}")

    chains = {}
    ligands = {}
    for chain_name, seqnum in (("A", 201), ("B", 201)):
        ligands[f"{chain_name}"] = find_ligand(structure, chain_name, seqnum)
        ligand = ligands[f"{chain_name}"]
        if ligand is None:
            raise RuntimeError(f"T9C {chain_name}{seqnum} was not found")
        if len(ligand) == 0:
            raise RuntimeError(f"T9C {chain_name}{seqnum} contains no atoms")
    incomplete_near = {}

    for chain_name in ("A", "B"):
        ligand = ligands[chain_name]
        completeness_info = completeness(structure, chain_name)
        incomplete_near[chain_name] = {}
        for cutoff in (5.0, 8.0):
            near = []
            incomplete = []
            for residue_chain_name, residue in all_polymer_residues(structure):
                distance = residue_min_distance(residue, ligand)
                if distance <= cutoff:
                    rec = {
                        "chain": residue_chain_name,
                        "residue": residue_id(residue),
                        "minimum_distance_to_T9C": round(distance, 3),
                    }
                    near.append(rec)
                    complete_record = None
                    if residue_chain_name in ("A", "B"):
                        chain_complete = completeness(structure, residue_chain_name)["incomplete_residues"]
                        complete_record = next(
                            (item for item in chain_complete
                             if item["residue"] == residue_id(residue)),
                            None,
                        )
                    if complete_record:
                        incomplete.append({**rec, **complete_record})
            incomplete_near[chain_name][str(cutoff)] = {
                "nearby_residues": near,
                "incomplete_residues": incomplete,
            }

        unobs_for_chain = [r for r in unobserved if r["author_chain"] == chain_name]
        zero_for_chain = [r for r in zero_atoms if r["chain"] == chain_name]
        chains[chain_name] = {
            "deposited_polymer_sequence_length": deposited,
            "observed_polymer_residue_count": completeness_info["observed_polymer_residue_count"],
            "difference_deposited_minus_observed": deposited - completeness_info["observed_polymer_residue_count"],
            "unobserved_residue_metadata": unobs_for_chain,
            "explicit_zero_occupancy_atom_records": zero_for_chain,
            "missing_backbone_atoms_observed_fact": completeness_info["backbone_missing_observed"],
            "missing_sidechain_atoms_inferred_standard_template": completeness_info["sidechain_missing_inferred"],
            "incomplete_residues": completeness_info["incomplete_residues"],
            "binding_site_neighborhoods": incomplete_near[chain_name],
        }

    missing_near_assessment = {}
    for chain_name in ("A", "B"):
        missing_near_assessment[chain_name] = {
            "missing_residue_metadata": chains[chain_name]["unobserved_residue_metadata"],
            "coordinate_distance_assessment": "not_assessable_without_coordinates_for_unobserved_residue",
            "near_binding_site_conclusion": "cannot be determined from coordinates; missing residue metadata can only establish that the residue is unobserved",
        }

    def residue_identity_set(site: str, cutoff: str) -> set[str]:
        return {
            r["residue"]
            for r in chains[site]["binding_site_neighborhoods"][cutoff]["nearby_residues"]
        }

    a_near_5 = residue_identity_set("A", "5.0")
    b_near_5 = residue_identity_set("B", "5.0")
    a_near_8 = residue_identity_set("A", "8.0")
    b_near_8 = residue_identity_set("B", "8.0")
    comparable = {
        "assessment": "limited_cautious_comparison",
        "A_incomplete_residue_count": len(chains["A"]["incomplete_residues"]),
        "B_incomplete_residue_count": len(chains["B"]["incomplete_residues"]),
        "5A_neighborhood_residue_identity_overlap": len(a_near_5 & b_near_5),
        "5A_neighborhood_residue_identity_A_only": sorted(a_near_5 - b_near_5),
        "5A_neighborhood_residue_identity_B_only": sorted(b_near_5 - a_near_5),
        "8A_neighborhood_residue_identity_overlap": len(a_near_8 & b_near_8),
        "8A_neighborhood_residue_identity_A_only": sorted(a_near_8 - b_near_8),
        "8A_neighborhood_residue_identity_B_only": sorted(b_near_8 - a_near_8),
        "note": "This is a limited comparison of observed residue identities/counts and neighborhood lists; it does not establish equivalent density, occupancies, local conformations or scientific completeness.",
    }

    output = {
        "status": "read_only_structural_completeness_assessment",
        "source": str(SOURCE),
        "temporary_pdb": str(TEMP_PDB),
        "source_sha256": sha256(SOURCE),
        "temporary_pdb_sha256": sha256(TEMP_PDB),
        "gemmi_version": gemmi.__version__,
        "scope_disclaimer": "Observed facts are distinguished from standard-template inferences. Missing side-chain atoms are inferred, not direct deposition facts.",
        "deposited_sequence_length": deposited,
        "entity_mapping": mapping,
        "alternate_location_inventory": {
            "count": len(alternate_atoms),
            "records": alternate_atoms,
            "summary": "No alternate-location atoms found." if not alternate_atoms else "Alternate-location atoms found.",
        },
        "chains": chains,
        "missing_residue_near_site_assessment": missing_near_assessment,
        "site_comparability": comparable,
        "temporary_pdb_corroboration": pdb_inventory,
    }
    JSON_OUT.write_text(json.dumps(output, indent=2), encoding="utf-8")

    lines = [
        "# 8C3U (IL1B) structural completeness assessment",
        "",
        "**Read-only; observed facts and template inferences are separated below.**",
        "",
        "No structure was modified, receptor prepared or docking performed.",
        "",
        "## Evidence basis",
        "",
        f"- Original mmCIF: `{SOURCE}`",
        f"- Validated temporary PDB: `{TEMP_PDB}`",
        f"- Gemmi: {gemmi.__version__}",
        f"- Original mmCIF SHA-256: `{sha256(SOURCE)}`",
        f"- Temporary PDB SHA-256: `{sha256(TEMP_PDB)}`",
        "",
        "The temporary PDB is used only for corroboration. Missing residue metadata and atom/occupancy facts are assessed primarily from the original mmCIF.",
        "",
        "## Interpretation rules",
        "",
        "- **Observed fact:** residue/atom present in mmCIF/PDB coordinates or explicit unobserved/zero-occupancy metadata.",
        "- **Assumption/screening inference:** side-chain comparisons use standard heavy-atom sets only as screening inferences; absence is not a deposition fact and may reflect alternate interpretation, truncation or model representation.",
        "- Both chains A and B are included in each T9C A201/B201 neighborhood calculation to capture cross-chain contributions.",
        "",
        "## mmCIF entity and chain mapping",
        "",
        f"- A: {mapping['chains']['A']}",
        f"- B: {mapping['chains']['B']}",
        "- Unobserved-record author/label mapping is validated against `_struct_asym` and `_pdbx_poly_seq_scheme`.",
        "",
        "## Alternate-location inventory",
        "",
        f"- Alternate-location atom records: {len(alternate_atoms)}",
        "- No alternate-location atoms found." if not alternate_atoms else "- Alternate-location records: " + "; ".join(str(r) for r in alternate_atoms),
        "- Missing backbone atoms are reported only as absent from observed-coordinate residues (not inferred from sequence templates).",
        "- Missing/unobserved residues have no coordinates, so proximity to T9C cannot be calculated.",
        "",
        "## Deposited sequence versus observed residues",
        "",
        f"- Deposited polymer sequence length: {deposited}",
        "",
    ]
    for chain_name in ("A", "B"):
        c = chains[chain_name]
        lines += [
            f"### Chain {chain_name}",
            f"- Observed polymer residues: {c['observed_polymer_residue_count']}",
            f"- Deposited minus observed: {c['difference_deposited_minus_observed']}",
        ]
        unobs = c["unobserved_residue_metadata"]
        if unobs:
            lines.append("- Unobserved-residue metadata: " + "; ".join(
                f"{r['residue_name']} author chain {r['author_chain']} / label asym {r['label_asym_id']} / residue {r['residue_number']}"
                for r in unobs
            ))
        else:
            lines.append("- Unobserved-residue metadata: none")
        zero = c["explicit_zero_occupancy_atom_records"]
        lines.append("- Explicit zero-occupancy atom records: " + ("none" if not zero else str(zero)))

    lines += ["", "## Missing backbone atoms in observed residues", ""]
    for chain_name in ("A", "B"):
        data = chains[chain_name]["missing_backbone_atoms_observed_fact"]
        lines.append(f"### Chain {chain_name}")
        if data:
            for item in data:
                lines.append(f"- {item['residue']}: {', '.join(item['missing_atoms'])}")
        else:
            lines.append("- None observed for N, CA, C and O among the assessed residues.")

    lines += ["", "## Missing side-chain atoms in observed residues (standard-template screening inference only)", ""]
    for chain_name in ("A", "B"):
        data = chains[chain_name]["missing_sidechain_atoms_inferred_standard_template"]
        lines.append(f"### Chain {chain_name}")
        if data:
            for item in data:
                lines.append(f"- {item['residue']}: {', '.join(item['missing_atoms'])}")
        else:
            lines.append("- No standard heavy side-chain atoms inferred missing.")

    for chain_name in ("A", "B"):
        lines += ["", f"## T9C {chain_name}201 neighborhood completeness", ""]
        for cutoff in ("5.0", "8.0"):
            data = chains[chain_name]["binding_site_neighborhoods"][cutoff]
            lines.append(f"### Within {cutoff} Å")
            lines.append("- Nearby residues: " + (
                "; ".join(f"{r['chain']}:{r['residue']} ({r['minimum_distance_to_T9C']} Å)"
                          for r in data["nearby_residues"]) or "none"
            ))
            incomplete = data["incomplete_residues"]
            lines.append("- Incomplete residues among nearby residues: " + (
                "; ".join(f"{r['chain']}:{r['residue']}" for r in incomplete) or "none"
            ))

    lines += [
        "",
        "## Missing residues near binding sites",
        "",
    ]
    for chain_name in ("A", "B"):
        lines.append(
            f"- Chain {chain_name}: missing residue metadata "
            f"{chains[chain_name]['unobserved_residue_metadata'] or 'none'}; "
            "coordinate proximity is not assessable for residues with no coordinates."
        )

    lines += [
        "",
        "## Site completeness comparability",
        "",
        f"- A incomplete-residue count: {len(chains['A']['incomplete_residues'])}",
        f"- B incomplete-residue count: {len(chains['B']['incomplete_residues'])}",
        f"- 5 Å neighborhood overlap: {comparable['5A_neighborhood_residue_identity_overlap']}",
        f"- 5 Å A-only: {comparable['5A_neighborhood_residue_identity_A_only']}",
        f"- 5 Å B-only: {comparable['5A_neighborhood_residue_identity_B_only']}",
        f"- 8 Å neighborhood overlap: {comparable['8A_neighborhood_residue_identity_overlap']}",
        f"- 8 Å A-only: {comparable['8A_neighborhood_residue_identity_A_only']}",
        f"- 8 Å B-only: {comparable['8A_neighborhood_residue_identity_B_only']}",
        "- Limited cautious assessment: " + comparable["note"],
        "",
        "## Temporary PDB corroboration",
        "",
        f"- Polymer residue counts: {pdb_inventory['polymer_residue_counts']}",
        f"- Atom counts: {pdb_inventory['atom_counts']}",
        f"- Waters: {pdb_inventory['waters']}",
        f"- T9C: {pdb_inventory['t9c']}",
        "",
    ]
    REPORT.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote {REPORT}")
    print(f"Wrote {JSON_OUT}")


if __name__ == "__main__":
    main()
