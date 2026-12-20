"""Generate reproducible RDKit conformers and local steric-accessibility proxies.

This is a geometry screening aid for visual inspection in Discovery Studio. It
does not model a transition state, solvent, counterions, or reaction kinetics.
"""

from __future__ import annotations

import argparse
import csv
import json
from pathlib import Path

from rdkit import Chem
from rdkit.Chem import AllChem, rdFreeSASA


MOLECULES = [
    ("fluoxetine_target", "CNCCC(Oc1ccc(C(F)(F)F)cc1)c1ccccc1", "target molecule"),
    ("amino_ketone", "CNCCC(=O)c1ccccc1", "step 1 carbonyl substrate"),
    ("amino_alcohol", "CNCCC(O)c1ccccc1", "step 1 product / step 2 nucleophile"),
    ("aryl_fluoride", "Fc1ccc(C(F)(F)F)cc1", "step 2 aryl electrophile"),
]


def center_indices(mol: Chem.Mol, name: str) -> list[int]:
    if name == "amino_ketone":
        match = mol.GetSubstructMatch(Chem.MolFromSmarts("[CX3](=O)"))
        return [match[0]] if match else []
    if name == "aryl_fluoride":
        match = mol.GetSubstructMatch(Chem.MolFromSmarts("[c]-[F]"))
        return [match[0], match[1]] if match else []
    if name == "amino_alcohol":
        match = mol.GetSubstructMatch(Chem.MolFromSmarts("[CX4]-[OX2H]"))
        return [match[1]] if match else []
    if name == "fluoxetine_target":
        match = mol.GetSubstructMatch(Chem.MolFromSmarts("[C]-[O]-[c]"))
        return [match[1]] if match else []
    return []


def generate(name: str, smiles: str, label: str, n: int, seed: int, writer, representative_writer) -> dict:
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        raise ValueError(f"Invalid SMILES for {name}")
    mol = Chem.AddHs(mol)
    mol.SetProp("_Name", name)
    mol.SetProp("ROLE", label)
    params = AllChem.ETKDGv3()
    params.randomSeed = seed
    params.numThreads = 0
    conf_ids = list(AllChem.EmbedMultipleConfs(mol, numConfs=n, params=params))
    if not conf_ids:
        raise RuntimeError(f"No conformers generated for {name}")

    props = AllChem.MMFFGetMoleculeProperties(mol, mmffVariant="MMFF94s")
    if props is None:
        raise RuntimeError(f"MMFF94s parameters unavailable for {name}")
    centers = center_indices(mol, name)
    rows = []
    energies_by_conf = {}
    for cid in conf_ids:
        ff = AllChem.MMFFGetMoleculeForceField(mol, props, confId=cid)
        ff.Minimize(maxIts=500)
        energy = float(ff.CalcEnergy())
        energies_by_conf[cid] = energy
        # Bondi radii, in Angstrom; used only for a qualitative SASA proxy.
        radii = [1.2 if a.GetSymbol() == "H" else 1.7 if a.GetSymbol() == "C" else
                 1.55 if a.GetSymbol() in {"N", "O"} else 1.8 if a.GetSymbol() == "F" else 1.8
                 for a in mol.GetAtoms()]
        total_sasa = float(rdFreeSASA.CalcSASA(mol, radii, confIdx=cid))
        for atom_idx in centers:
            atom = mol.GetAtomWithIdx(atom_idx)
            neighbor_heavy = [n.GetIdx() for n in atom.GetNeighbors() if n.GetAtomicNum() > 1]
            center_area = float(atom.GetDoubleProp("SASA"))
            rows.append({
                "conformer": cid,
                "mmff94s_energy_kcal_mol": energy,
                "reactive_atom_index_0based": atom_idx,
                "reactive_atom_symbol": atom.GetSymbol(),
                "reactive_atom_sasa_A2": float(center_area),
                "neighbor_heavy_atom_count": len(neighbor_heavy),
                "total_sasa_A2": total_sasa,
            })
        mol.SetProp("CONFORMER_ID", str(cid))
        mol.SetProp("MMFF94S_ENERGY_KCAL_MOL", f"{energy:.6f}")
        writer.write(mol, confId=cid)
    representative_id = min(energies_by_conf, key=energies_by_conf.get)
    mol.SetProp("_Name", f"{name}_lowest_MMFF94s")
    mol.SetProp("CONFORMER_ID", str(representative_id))
    mol.SetProp("MMFF94S_ENERGY_KCAL_MOL", f"{energies_by_conf[representative_id]:.6f}")
    representative_writer.write(mol, confId=representative_id)
    return {
        "name": name,
        "label": label,
        "smiles": Chem.MolToSmiles(Chem.RemoveHs(mol), canonical=True, isomericSmiles=True),
        "atom_count_with_hydrogens": mol.GetNumAtoms(),
        "conformers_generated": len(conf_ids),
        "reactive_center_atom_indices_0based": centers,
        "metrics": rows,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--conformers", type=int, default=30)
    parser.add_argument("--seed", type=int, default=20261220)
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    sdf_path = args.output_dir / "fluoxetine_route_conformers.sdf"
    representative_path = args.output_dir / "representative_conformers.sdf"
    result = {"method": "RDKit ETKDGv3 + MMFF94s minimization; Bondi-radius SASA proxy",
              "seed": args.seed, "requested_conformers_per_molecule": args.conformers,
              "interpretation": "Geometry and solvent-accessible surface area are screening proxies only; no reaction complex, solvent, transition state, or kinetic prediction.",
              "molecules": []}
    with Chem.SDWriter(str(sdf_path)) as writer, Chem.SDWriter(str(representative_path)) as representative_writer:
        for name, smiles, label in MOLECULES:
            result["molecules"].append(generate(name, smiles, label, args.conformers, args.seed, writer, representative_writer))

    json_path = args.output_dir / "accessibility_metrics.json"
    json_path.write_text(json.dumps(result, indent=2), encoding="utf-8")
    csv_path = args.output_dir / "accessibility_metrics.csv"
    fields = ["molecule", "label", "reactive_atom_index_0based", "atom_symbol", "n", "center_sasa_mean_A2", "center_sasa_sd_A2", "center_sasa_min_A2", "center_sasa_max_A2", "energy_min_kcal_mol", "energy_span_kcal_mol"]
    with csv_path.open("w", newline="", encoding="utf-8-sig") as handle:
        out = csv.DictWriter(handle, fieldnames=fields)
        out.writeheader()
        for mol_data in result["molecules"]:
            by_center = {}
            for metric in mol_data["metrics"]:
                by_center.setdefault(metric["reactive_atom_index_0based"], []).append(metric)
            for atom_idx, metrics in by_center.items():
                areas = [x["reactive_atom_sasa_A2"] for x in metrics]
                energies = [x["mmff94s_energy_kcal_mol"] for x in metrics]
                mean = sum(areas) / len(areas)
                sd = (sum((x - mean) ** 2 for x in areas) / max(1, len(areas) - 1)) ** 0.5
                out.writerow({"molecule": mol_data["name"], "label": mol_data["label"],
                              "reactive_atom_index_0based": atom_idx,
                              "atom_symbol": metrics[0]["reactive_atom_symbol"], "n": len(areas),
                              "center_sasa_mean_A2": round(mean, 3), "center_sasa_sd_A2": round(sd, 3),
                              "center_sasa_min_A2": round(min(areas), 3), "center_sasa_max_A2": round(max(areas), 3),
                              "energy_min_kcal_mol": round(min(energies), 3),
                              "energy_span_kcal_mol": round(max(energies) - min(energies), 3)})
    print(json.dumps({"sdf": str(sdf_path), "representative_sdf": str(representative_path), "json": str(json_path), "csv": str(csv_path),
                      "molecules": len(result["molecules"]), "conformers_per_molecule": args.conformers}, indent=2))


if __name__ == "__main__":
    main()
