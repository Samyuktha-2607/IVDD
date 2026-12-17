import json
import re
from collections import defaultdict
from pathlib import Path

import gemmi


ROOT = Path(r"C:\Users\ponna\Desktop\3-1 project\IVDD\discdocknet")
RAW = ROOT / "backend" / "data" / "raw" / "protein_structures"
OUT = ROOT / "backend" / "data" / "analysis" / "protein_structure_audit"
IDS = ["4KIK", "8C3U", "2OW9", "9IHN", "4I5I", "4ZZI", "5BTR"]
METAL_IDS = {"ZN", "MG", "CA", "FE", "MN", "CU", "NI", "CO", "K", "NA", "CL"}


def clean_cif_value(value):
    value = str(value).strip()
    if value.startswith(";") and value.endswith(";"):
        value = value[1:-1].strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
        value = value[1:-1]
    return value


def cif_category(block, prefix):
    try:
        table = block.get_mmcif_category(prefix)
    except Exception:
        return {}
    return {key: [clean_cif_value(v) for v in values] for key, values in table.items()}


def seq_length(sequence):
    sequence = clean_cif_value(sequence)
    sequence = sequence.replace("\n", "")
    sequence = re.sub(r"\([A-Z0-Z]+\)", "X", sequence)
    return len(sequence)


def residue_identifier(residue):
    insertion = residue.seqid.num
    return f"{residue.name} {residue.seqid.num}{residue.seqid.icode.strip()}"


def atom_position(atom):
    pos = atom.pos
    return [round(pos.x, 3), round(pos.y, 3), round(pos.z, 3)]


def atom_altloc(atom):
    alt = getattr(atom, "altloc", "")
    return "" if alt in ("\x00", "") else str(alt)


def coords_near(residue, protein_atoms, cutoff=5.0):
    nearby = set()
    for atom in residue:
        for pchain, pres, patom in protein_atoms:
            if atom.pos.dist(patom.pos) <= cutoff:
                nearby.add((pchain, pres))
    return sorted(nearby)


def audit(pdb_id):
    path = RAW / f"{pdb_id}.cif"
    block = gemmi.cif.read(str(path)).sole_block()
    structure = gemmi.read_structure(str(path))

    entity_poly = cif_category(block, "_entity_poly.")
    chem_comp = cif_category(block, "_chem_comp.")
    struct_asym = cif_category(block, "_struct_asym.")
    unobs = cif_category(block, "_pdbx_unobs_or_zero_occ_residues.")
    seq_diffs = cif_category(block, "_struct_ref_seq_dif.")

    entity_sequences = {}
    if "entity_id" in entity_poly:
        for i, entity_id in enumerate(entity_poly["entity_id"]):
            sequence = entity_poly.get("pdbx_seq_one_letter_code", [""] * len(entity_poly["entity_id"]))[i]
            entity_sequences[entity_id] = seq_length(sequence)

    chem_names = {}
    if "id" in chem_comp:
        for i, comp_id in enumerate(chem_comp["id"]):
            names = chem_comp.get("name", [""] * len(chem_comp["id"]))
            chem_names[comp_id] = names[i] if i < len(names) else ""

    asym_to_entity = {}
    if "id" in struct_asym:
        for i, asym in enumerate(struct_asym["id"]):
            entities = struct_asym.get("entity_id", [""] * len(struct_asym["id"]))
            asym_to_entity[asym] = entities[i] if i < len(entities) else ""

    chains = []
    polymer_residue_counts = {}
    all_residue_records = []
    ligand_locations = []
    nonpolymer_components = defaultdict(list)
    metals = []
    alternate_atoms = []
    occupancy_issues = []
    nonstandard_polymer_residues = set()

    protein_atoms = []
    for model in structure:
        for chain in model:
            chain_res = []
            polymer_count = 0
            for residue in chain:
                is_polymer = residue.entity_type == gemmi.EntityType.Polymer
                rec = {
                    "name": residue.name,
                    "identifier": residue_identifier(residue),
                    "het_flag": residue.het_flag,
                    "entity_type": str(residue.entity_type),
                    "subchain": residue.subchain,
                }
                all_residue_records.append({"chain": chain.name, **rec})
                if is_polymer:
                    polymer_count += 1
                    if residue.name.upper() not in {
                        "ALA", "ARG", "ASN", "ASP", "CYS", "GLN", "GLU", "GLY", "HIS",
                        "ILE", "LEU", "LYS", "MET", "PHE", "PRO", "SER", "THR", "TRP",
                        "TYR", "VAL", "SEC", "PYL",
                    }:
                        nonstandard_polymer_residues.add(residue.name)
                    for atom in residue:
                        protein_atoms.append((chain.name, residue_identifier(residue), atom))
                chain_res.append(rec)
                for atom in residue:
                    alt = atom_altloc(atom)
                    if alt:
                        alternate_atoms.append({
                            "chain": chain.name,
                            "residue": residue_identifier(residue),
                            "atom": atom.name,
                            "altloc": alt,
                            "occupancy": atom.occ,
                            "coordinates": atom_position(atom),
                        })
                    if atom.occ < 0 or atom.occ > 1 or abs(atom.occ - 1) > 1e-6:
                        occupancy_issues.append({
                            "chain": chain.name,
                            "residue": residue_identifier(residue),
                            "atom": atom.name,
                            "occupancy": atom.occ,
                            "altloc": alt,
                        })
                if not is_polymer:
                    comp_id = residue.name
                    loc = {
                        "chain": chain.name,
                        "residue": residue_identifier(residue),
                        "subchain": residue.subchain,
                        "coordinates": [atom_position(atom) for atom in residue],
                    }
                    nonpolymer_components[comp_id].append(loc)
                    if comp_id.upper() in METAL_IDS:
                        metals.append({**loc, "component_id": comp_id.upper(), "name": chem_names.get(comp_id.upper(), "")})
                    elif residue.name.upper() not in {"HOH", "WAT", "DOD"}:
                        ligand_locations.append({**loc, "component_id": comp_id, "name": chem_names.get(comp_id, "")})
            polymer_residue_counts[chain.name] = polymer_count
            chains.append({
                "identifier": chain.name,
                "modeled_polymer_residue_count": polymer_count,
                "residues": chain_res,
            })
        break

    missing = []
    if unobs:
        keys = set(unobs)
        if "PDB_model_num" in keys or "model_num" in keys:
            pass
        length = max([len(v) for v in unobs.values()], default=0)
        for i in range(length):
            def get(name):
                vals = unobs.get(name, [])
                return clean_cif_value(vals[i]) if i < len(vals) else ""
            chain = get("auth_asym_id") or get("label_asym_id")
            if chain:
                missing.append({
                    "chain": chain,
                    "residue_name": get("PDB_residue_name") or get("label_comp_id"),
                    "auth_seq_id": get("PDB_seq_num") or get("auth_seq_id"),
                    "insertion_code": get("PDB_ins_code") or get("pdbx_PDB_ins_code"),
                    "source": "pdbx_unobs_or_zero_occ_residues",
                })

    mutations = []
    if seq_diffs:
        length = max([len(v) for v in seq_diffs.values()], default=0)
        for i in range(length):
            def get(name):
                vals = seq_diffs.get(name, [])
                return clean_cif_value(vals[i]) if i < len(vals) else ""
            mutations.append({
                "chain": get("pdbx_pdb_strand_id") or get("pdbx_auth_asym_id") or get("auth_asym_id"),
                "seq_id": get("pdbx_auth_seq_num") or get("pdbx_seq_num") or get("seq_num"),
                "insert_code": get("pdbx_pdb_ins_code"),
                "observed": get("details"),
                "deposited_monomer": get("mon_id"),
                "reference_monomer": get("db_mon_id"),
                "source": "struct_ref_seq_dif",
            })

    return {
        "pdb_id": pdb_id,
        "chains": chains,
        "polymer_residue_counts": polymer_residue_counts,
        "entity_sequences": entity_sequences,
        "missing_residue_metadata": missing,
        "sequence_differences": mutations,
        "nonstandard_polymer_residues": sorted(nonstandard_polymer_residues),
        "nonpolymer_components": {k: v for k, v in nonpolymer_components.items() if k},
        "ligands": ligand_locations,
        "metals": metals,
        "alternate_conformations": alternate_atoms,
        "occupancy_issues": occupancy_issues,
        "protein_atoms": protein_atoms,
        "parsing_limitations": [],
    }


def compact_result(result):
    result = dict(result)
    result.pop("protein_atoms", None)
    for chain in result.get("chains", []):
        chain.pop("residue_record", None)
    return result


def nearby_targets(result, component_ids, cutoff=5.0):
    protein_atoms = result.get("protein_atoms", [])
    path = RAW / f"{result['pdb_id']}.cif"
    structure = gemmi.read_structure(str(path))
    output = {}
    for model in structure:
        for chain in model:
            for residue in chain:
                if residue.name.upper() not in component_ids:
                    continue
                nearby = coords_near(residue, protein_atoms, cutoff)
                output.setdefault(residue.name.upper(), []).append({
                    "chain": chain.name,
                    "residue": residue_identifier(residue),
                    "nearby_protein_residues_within_5A": [f"{c}:{r}" for c, r in nearby],
                    "coordinates": [atom_position(atom) for atom in residue],
                })
        break
    return output


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    results = {}
    for pdb_id in IDS:
        result = audit(pdb_id)
        if pdb_id == "9IHN":
            result["targeted_nearby_residue_analysis"] = nearby_targets(result, {"ADP", "MG", "A1I4G"})
        if pdb_id == "2OW9":
            result["targeted_nearby_residue_analysis"] = nearby_targets(result, {"ZN", "CA", "SP6"})
        if pdb_id == "4I5I":
            result["targeted_nearby_residue_analysis"] = nearby_targets(result, {"4I5", "NAD", "ZN"})
        if pdb_id == "4ZZI":
            result["targeted_nearby_residue_analysis"] = nearby_targets(result, {"4TQ", "1NS", "ZN"})
        if pdb_id == "5BTR":
            result["targeted_nearby_residue_analysis"] = nearby_targets(result, {"STL", "ZN"})
        results[pdb_id] = result

    (OUT / "protein_structure_audit.json").write_text(
        json.dumps({k: compact_result(v) for k, v in results.items()}, indent=2),
        encoding="utf-8",
    )

    lines = [
        "# Coordinate-level protein structure audit",
        "",
        "Generated with Gemmi read-only parsing. Observed coordinates are distinguished from metadata-derived missing-residue records.",
        "",
    ]
    for pdb_id in IDS:
        r = results[pdb_id]
        lines += [f"## {pdb_id}", "", "### Observed polymer chains"]
        for chain in r["chains"]:
            if chain["modeled_polymer_residue_count"]:
                lines.append(f"- Chain {chain['identifier']}: {chain['modeled_polymer_residue_count']} modeled polymer residues")
        lines += ["", "### Metadata"]
        lines.append(f"- Entity sequence lengths: {r['entity_sequences']}")
        lines.append(f"- Missing residue metadata records: {len(r['missing_residue_metadata'])}")
        if r["missing_residue_metadata"]:
            lines.append("  " + "; ".join(str(x) for x in r["missing_residue_metadata"]))
        lines.append(f"- Sequence differences: {r['sequence_differences'] or 'none reported'}")
        lines += ["", "### Non-polymer components observed"]
        for comp, locs in r["nonpolymer_components"].items():
            if comp.upper() != "":
                lines.append(f"- {comp}: {len(locs)} observed location(s)")
        lines += ["", "### Ligands"]
        lines.extend([f"- {x}" for x in r["ligands"]] or ["- None observed"])
        lines += ["", "### Metals"]
        lines.extend([f"- {x}" for x in r["metals"]] or ["- None observed"])
        lines += ["", "### Alternate conformations / occupancy"]
        lines.append(f"- Alternate atom records: {len(r['alternate_conformations'])}")
        lines.append(f"- Occupancy records outside 1.0 or 0-1: {len(r['occupancy_issues'])}")
        if "targeted_nearby_residue_analysis" in r:
            lines += ["", "### Targeted 5 A residue analysis"]
            lines.extend([f"- {k}: {v}" for k, v in r["targeted_nearby_residue_analysis"].items()])
        lines += ["", "### Parsing limitations"]
        lines.extend([f"- {x}" for x in r["parsing_limitations"]] or ["- None identified"])
        lines.append("")

    lines += [
        "## SIRT1 cross-comparison",
        "",
        "- 4I5I: catalytic-pocket/NAD co-complex context; 4I5 is an EX527 analogue.",
        "- 4ZZI: activator/allosteric context; 4TQ is the deposited small-molecule activator.",
        "- 5BTR: resveratrol/STAC allosteric context; STL=resveratrol.",
        "",
        "Detailed residue-level pocket comparisons require residue-number mapping and focused 5 A analysis beyond this coordinate inventory.",
    ]
    (OUT / "protein_structure_audit.md").write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    main()
