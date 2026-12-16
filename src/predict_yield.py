from __future__ import annotations

import argparse
import json
import math
from pathlib import Path

import numpy as np
from rxnfp.models import SmilesClassificationModel


def main() -> None:
    parser = argparse.ArgumentParser(description="Predict reaction yields with RXNfp yield-BERT.")
    parser.add_argument("--checkpoint", required=True, help="Path to a trained rxn_yields checkpoint")
    parser.add_argument("--input", required=True, help="Text file with one reaction SMILES per line")
    parser.add_argument("--output", required=True, help="JSON output path")
    parser.add_argument(
        "--scaler-json",
        help="Scaler metadata from src/extract_yield_scaler.py; alternatively pass mean and std",
    )
    parser.add_argument(
        "--yield-mean", type=float,
        help="Training-split mean of the model's scaled-yield labels (fraction units)",
    )
    parser.add_argument(
        "--yield-std", type=float,
        help="Training-split standard deviation of the model's scaled-yield labels (fraction units)",
    )
    args = parser.parse_args()

    if args.scaler_json:
        if args.yield_mean is not None or args.yield_std is not None:
            parser.error("Use --scaler-json or --yield-mean/--yield-std, not both")
        scaler = json.loads(Path(args.scaler_json).read_text(encoding="utf-8"))
        args.yield_mean = float(scaler["mean_fraction"])
        args.yield_std = float(scaler["std_fraction_sample"])

    if (args.yield_mean is None) != (args.yield_std is None):
        parser.error("--yield-mean and --yield-std must be provided together")
    if args.yield_std is not None and args.yield_std <= 0:
        parser.error("--yield-std must be greater than zero")

    reactions = [
        line.strip()
        for line in Path(args.input).read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]
    model = SmilesClassificationModel(
        "bert",
        args.checkpoint,
        num_labels=1,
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
    predictions = np.asarray(predictions).reshape(-1)

    payload = []
    for reaction, prediction in zip(reactions, predictions):
        score = float(prediction)
        item = {
            "reaction_smiles": reaction,
            "predicted_standardized_yield": score,
            "score_type": "standardized regression output; not a percentage",
        }
        if args.yield_mean is not None and args.yield_std is not None:
            yield_fraction = score * args.yield_std + args.yield_mean
            yield_percent = yield_fraction * 100
            item.update(
                {
                    "training_label_mean_fraction": args.yield_mean,
                    "training_label_std_fraction": args.yield_std,
                    "predicted_yield_percent": yield_percent,
                    "yield_percent_in_physical_range": math.isfinite(yield_percent)
                    and 0 <= yield_percent <= 100,
                    "score_type": "inverse-scaled predicted yield percent",
                }
            )
        payload.append(item)

    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(json.dumps(payload, indent=2))


if __name__ == "__main__":
    main()
