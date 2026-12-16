"""Generate and run reproducible PM7 geometry optimizations for project structures."""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
from pathlib import Path

from rdkit import Chem
from rdkit.Chem import AllChem

ROOT = Path(__file__).resolve().parents[1]
STRUCTURES = {
    "fluoxetine_target": "CNCCC(c1ccccc1)Oc1ccc(cc1)C(F)(F)F",
    "fluoxetine_amino_alcohol": "CNCCC(O)c1ccccc1",
    "fluoxetine_amino_ketone": "CNCCC(=O)c1ccccc1",
    "p_chloro_trifluoromethylbenzene": "Clc1ccc(C(F)(F)F)cc1",
    "p_fluoro_trifluoromethylbenzene": "Fc1ccc(C(F)(F)F)cc1",
    "dimethyl_amino_alcohol": "CN(C)CCC(O)c1ccccc1",
    "dimethyl_fluoxetine_ether": "CN(C)CCC(Oc1ccc(C(F)(F)F)cc1)c1ccccc1",
}


def prepare(name: str, smiles: str, out_dir: Path, seed: int) -> None:
    mol = Chem.AddHs(Chem.MolFromSmiles(smiles))
    params = AllChem.ETKDGv3()
    params.randomSeed = seed
    if AllChem.EmbedMolecule(mol, params) < 0:
        raise RuntimeError(f"RDKit conformer generation failed for {name}")
    if AllChem.MMFFHasAllMoleculeParams(mol):
        AllChem.MMFFOptimizeMolecule(mol, maxIters=1000)
    conf = mol.GetConformer()
    lines = ["PM7 PRECISE", f"{name} | RDKit ETKDGv3 seed={seed}; MMFF94 preoptimization", "Neutral gas-phase geometry optimization"]
    for atom in mol.GetAtoms():
        pos = conf.GetAtomPosition(atom.GetIdx())
        lines.append(f"{atom.GetSymbol():2s} {pos.x: .8f} 1 {pos.y: .8f} 1 {pos.z: .8f} 1")
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / f"{name}.mop").write_text("\n".join(lines) + "\n", encoding="ascii")


def parse_output(path: Path) -> dict:
    text = path.read_text(errors="replace")
    def match(pattern: str):
        m = re.search(pattern, text, re.I | re.M)
        return float(m.group(1)) if m else None
    return {
        "final_heat_of_formation_kcal_mol": match(r"FINAL HEAT OF FORMATION\s*=\s*(-?[\d.]+)"),
        "dipole_debye": match(r"SUM\s+[-\d.]+\s+[-\d.]+\s+[-\d.]+\s+([\d.]+)"),
        "homo_ev": match(r"HOMO LUMO ENERGIES\s*\(EV\)\s*=\s*([-\d.]+)"),
        "lumo_ev": match(r"HOMO LUMO ENERGIES\s*\(EV\)\s*=\s*[-\d.]+\s+([-\d.]+)"),
        "optimization_converged": "JOB ENDED NORMALLY" in text,
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--mopac", default="mopac", help="MOPAC executable path")
    parser.add_argument("--seed", type=int, default=20261217)
    parser.add_argument("--prepare-only", action="store_true")
    parser.add_argument("--parse-only", action="store_true", help="Rebuild summary from existing MOPAC outputs")
    args = parser.parse_args()
    base = ROOT / "data" / "results" / "mopac"
    inputs, outputs = base / "inputs", base / "outputs"
    records = []
    for name, smiles in STRUCTURES.items():
        run_dir = inputs / name
        if not args.parse_only:
            prepare(name, smiles, run_dir, args.seed)
        if not args.prepare_only and not args.parse_only:
            exe = shutil.which(args.mopac) or args.mopac
            subprocess.run([exe, f"{name}.mop"], cwd=run_dir, check=True, capture_output=True, text=True)
            raw = run_dir / f"{name}.out"
            destination = outputs / name
            destination.mkdir(parents=True, exist_ok=True)
            shutil.copy2(raw, destination / raw.name)
            for ext in (".arc", ".mgf"):
                f = run_dir / f"{name}{ext}"
                if f.exists():
                    shutil.copy2(f, destination / f.name)
        if not args.prepare_only:
            raw = outputs / name / f"{name}.out" if args.parse_only else run_dir / f"{name}.out"
            records.append({"name": name, "smiles": smiles, **parse_output(raw)})
    if not args.prepare_only:
        (base / "summary.json").write_text(json.dumps(records, indent=2), encoding="utf-8")
        print(json.dumps(records, indent=2))


if __name__ == "__main__":
    main()
