"""Convert one AiZynthFinder route tree into forward reaction SMILES inputs."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

from rdkit import Chem


def canonical_smiles(smiles: str) -> str:
    molecule = Chem.MolFromSmiles(smiles)
    if molecule is None:
        raise ValueError(f"cannot parse route molecule SMILES: {smiles}")
    return Chem.MolToSmiles(molecule, canonical=True, isomericSmiles=True)


def extract_steps(molecule_node: dict, steps: list[dict]) -> None:
    for reaction in (child for child in molecule_node.get("children", []) if child.get("type") == "reaction"):
        precursor_nodes = [child for child in reaction.get("children", [])
                           if child.get("type") == "mol" and child.get("smiles")]
        if not precursor_nodes:
            raise ValueError("route reaction has no precursor molecules")
        precursor_nodes.sort(key=lambda child: canonical_smiles(child["smiles"]))
        reactants = [canonical_smiles(child["smiles"]) for child in precursor_nodes]
        product = canonical_smiles(molecule_node.get("smiles", ""))
        for child in reaction.get("children", []):
            if child.get("type") == "mol":
                extract_steps(child, steps)
        metadata = reaction.get("metadata", {})
        steps.append({
            "step": len(steps) + 1,
            "reaction_smiles": f"{'.'.join(reactants)}>>{product}",
            "reactants": reactants,
            "product": product,
            "classification": metadata.get("classification"),
            "policy_name": metadata.get("policy_name"),
            "policy_probability": metadata.get("policy_probability"),
            "precursor_in_stock": [child.get("in_stock") for child in precursor_nodes],
        })


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, help="AiZynthFinder routes JSON")
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--route-index", type=int, help="Zero-based route index; defaults to the first solved route")
    parser.add_argument("--allow-unsolved", action="store_true", help="Extract an incomplete route for diagnostic use")
    args = parser.parse_args()

    routes = json.loads(Path(args.input).read_text(encoding="utf-8"))
    if not isinstance(routes, list) or not routes:
        parser.error("AiZynthFinder output does not contain a non-empty route list")
    if args.route_index is None:
        route_index = next((i for i, item in enumerate(routes)
                            if item.get("metadata", {}).get("is_solved") is True), None)
        if route_index is None:
            parser.error("no solved route found; provide a literature route separately or inspect the output")
    else:
        route_index = args.route_index
    if not 0 <= route_index < len(routes):
        parser.error("route index is absent from the AiZynthFinder route list")
    route = routes[route_index]
    solved = route.get("metadata", {}).get("is_solved")
    if solved is not True and not args.allow_unsolved:
        parser.error("selected route is not marked solved; choose a solved route or pass --allow-unsolved for diagnostics")
    steps: list[dict] = []
    extract_steps(route, steps)
    if not steps:
        parser.error("selected route contains no reactions")

    out_dir = Path(args.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    payload = {
        "source_file": str(Path(args.input)),
        "route_index": route_index,
        "target_smiles": route.get("smiles"),
        "is_solved": route.get("metadata", {}).get("is_solved"),
        "route_scores": route.get("scores", {}),
        "steps": steps,
        "starting_materials": [
            {"smiles": node.get("smiles"), "in_stock": node.get("in_stock")}
            for node in _leaves(route)
        ],
    }
    (out_dir / "route_steps.json").write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    (out_dir / "reaction_smiles.txt").write_text("\n".join(step["reaction_smiles"] for step in steps) + "\n", encoding="utf-8")
    print(json.dumps({"steps": len(steps), "is_solved": payload["is_solved"],
                      "route_steps": str(out_dir / "route_steps.json"),
                      "reaction_smiles": str(out_dir / "reaction_smiles.txt")}, indent=2, ensure_ascii=False))


def _leaves(node: dict):
    if node.get("type") == "mol":
        reaction_children = [child for child in node.get("children", []) if child.get("type") == "reaction"]
        if not reaction_children:
            yield node
        for reaction in reaction_children:
            for child in reaction.get("children", []):
                yield from _leaves(child)


if __name__ == "__main__":
    main()
