"""Run ASKCOS Context Recommender on one reaction SMILES per input line."""
from __future__ import annotations

import argparse
import json
from pathlib import Path

import requests


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, help="Text file with one forward reaction SMILES per line")
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--endpoint", default="http://127.0.0.1:9901/api/v2/condition/FP")
    parser.add_argument("--n-conditions", type=int, default=5)
    parser.add_argument("--timeout", type=int, default=180)
    args = parser.parse_args()

    input_path = Path(args.input)
    reactions = [line.strip() for line in input_path.read_text(encoding="utf-8").splitlines() if line.strip()]
    if not reactions:
        parser.error(f"no reaction SMILES found in {input_path}")
    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    manifest = {"input": str(input_path), "endpoint": args.endpoint,
                "n_conditions": args.n_conditions, "results": []}

    for index, reaction in enumerate(reactions, 1):
        response = requests.post(args.endpoint,
                                 json={"smiles": reaction, "n_conditions": args.n_conditions},
                                 timeout=args.timeout)
        response.raise_for_status()
        data = response.json()
        output = output_dir / f"step{index}.json"
        output.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        manifest["results"].append({"step": index, "reaction_smiles": reaction, "output": output.name})
        print(f"step {index}: {output}")

    (output_dir / "manifest.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
