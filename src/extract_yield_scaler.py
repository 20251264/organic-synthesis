from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path

import pandas as pd


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Extract the training-label scaler used to inverse-transform RXN Yields outputs."
    )
    parser.add_argument("--input", required=True, help="milligram_train_random_split.tsv")
    parser.add_argument("--output", required=True, help="Scaler metadata JSON output")
    args = parser.parse_args()

    source = Path(args.input)
    frame = pd.read_csv(source, sep="\t", index_col=0)
    if frame.shape[1] != 2:
        raise ValueError(f"Expected reaction and label columns after index, found {frame.shape[1]}")

    labels = pd.to_numeric(frame.iloc[:, 1], errors="raise")
    metadata = {
        "source_file": source.name,
        "source_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
        "rows": int(labels.notna().sum()),
        "label_column": str(frame.columns[1]),
        "label_units": "fraction (yield_percent / 100)",
        "mean_fraction": float(labels.mean()),
        "std_fraction_sample": float(labels.std(ddof=1)),
        "std_ddof": 1,
        "inverse_transform": "yield_percent = (standardized_prediction * std_fraction_sample + mean_fraction) * 100",
    }

    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    print(json.dumps(metadata, indent=2))


if __name__ == "__main__":
    main()
