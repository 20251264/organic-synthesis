from __future__ import annotations

import argparse
import json
from pathlib import Path

from rxnfp.models import SmilesClassificationModel


def main() -> None:
    parser = argparse.ArgumentParser(description="Predict reaction yields with RXNfp yield-BERT.")
    parser.add_argument("--checkpoint", required=True, help="Path to a trained rxn_yields checkpoint")
    parser.add_argument("--input", required=True, help="Text file with one reaction SMILES per line")
    parser.add_argument("--output", required=True, help="JSON output path")
    args = parser.parse_args()

    reactions = [line.strip() for line in Path(args.input).read_text(encoding="utf-8").splitlines() if line.strip()]
    model = SmilesClassificationModel(
        "bert", args.checkpoint, num_labels=1,
        args={
            "regression": True,
            "max_seq_length": 300,
            "use_cuda": False,
            "use_multiprocessing": False,
            "silent": True,
        },
        use_cuda=False,
    )
    predictions, _ = model.predict(reactions)
    payload = [
        {
            "reaction_smiles": reaction,
            "predicted_standardized_yield": float(prediction),
            "score_type": "standardized regression output; not a percentage",
        }
        for reaction, prediction in zip(reactions, predictions)
    ]
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(json.dumps(payload, indent=2))


if __name__ == "__main__":
    main()

