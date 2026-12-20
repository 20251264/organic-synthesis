"""Validate a target JSON and create an isolated workspace with a structure image."""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

from rdkit import Chem
from rdkit.Chem import Draw


def slugify(value: str) -> str:
    slug = re.sub(r"[^a-zA-Z0-9가-힣]+", "-", value.strip().lower()).strip("-")
    if not slug:
        raise ValueError("target_name must contain letters or numbers")
    return slug[:80]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, help="JSON with target_name and target_smiles")
    parser.add_argument("--output-dir", help="Workspace path; defaults to data/targets/<slug>")
    parser.add_argument("--overwrite", action="store_true", help="Replace files in an existing workspace")
    args = parser.parse_args()

    source = Path(args.input)
    payload = json.loads(source.read_text(encoding="utf-8-sig"))
    name = str(payload.get("target_name", "")).strip()
    smiles = str(payload.get("target_smiles", "")).strip()
    if not name or not smiles:
        parser.error("input JSON must contain non-empty target_name and target_smiles")
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        parser.error("target_smiles is invalid; no workspace was written")

    workspace = Path(args.output_dir) if args.output_dir else Path("data/targets") / slugify(name)
    if workspace.exists() and any(workspace.iterdir()) and not args.overwrite:
        parser.error(f"workspace is not empty: {workspace}; choose another path or pass --overwrite")
    workspace.mkdir(parents=True, exist_ok=True)

    normalized = dict(payload)
    normalized["target_name"] = name
    normalized["target_smiles_input"] = smiles
    normalized["target_smiles_canonical"] = Chem.MolToSmiles(mol, canonical=True, isomericSmiles=True)
    normalized["structure_validation"] = "valid_rdkit_smiles"
    (workspace / "input.json").write_text(json.dumps(normalized, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    Draw.MolToFile(mol, str(workspace / "target_structure.png"), size=(1000, 700), legend=name)
    print(json.dumps({"workspace": str(workspace), "input": str(workspace / "input.json"),
                      "structure": str(workspace / "target_structure.png"),
                      "canonical_smiles": normalized["target_smiles_canonical"]}, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
