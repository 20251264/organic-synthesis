"""Query EPA EPI Suite's current web beta and save raw plus compact results."""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen


ENDPOINT = "https://episuite.dev/api/submit"
PROPERTIES = {
    "melting_point": "meltingPoint",
    "boiling_point": "boilingPoint",
    "vapor_pressure": "vaporPressure",
    "log_kow": "logKow",
    "water_solubility_logkow": "waterSolubilityFromLogKow",
    "water_solubility_waternt": "waterSolubilityFromWaterNt",
    "henrys_law_constant": "henrysLawConstant",
    "log_koc": "logKoc",
}


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--smiles", required=True)
    parser.add_argument("--name", default="")
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()
    args.output_dir.mkdir(parents=True, exist_ok=True)
    request = Request(
        ENDPOINT + "?" + urlencode({"smiles": args.smiles}),
        headers={"Accept": "application/json", "User-Agent": "organic-synthesis-course-project/1.0"},
    )
    with urlopen(request, timeout=120) as response:
        result = json.loads(response.read().decode("utf-8"))
        http_status = response.status
    raw_path = args.output_dir / "episuite_web_result.json"
    raw_path.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    summary = {
        "target_name": args.name or None,
        "input_smiles": args.smiles,
        "endpoint": ENDPOINT,
        "http_status": http_status,
        "retrieved_at_utc": datetime.now(timezone.utc).isoformat(),
        "chemical_properties": result.get("chemicalProperties", {}),
        "properties": {},
        "errors": result.get("errors", []),
        "limitations": [
            "EPI Suite estimates are screening predictions, not measurements.",
            "Neutral free-base structure was submitted; salt-form predictions may differ.",
            "The response includes several ECOSAR module errors because fluoxetine is outside those module input categories.",
        ],
    }
    for label, key in PROPERTIES.items():
        item = result.get(key) or {}
        estimate = item.get("estimatedValue") or item.get("selectedValue") or {}
        selected = item.get("selectedValue") or {}
        summary["properties"][label] = {
            "value": estimate.get("value"),
            "units": estimate.get("units"),
            "value_type": estimate.get("valueType"),
            "source": estimate.get("source"),
            "selected_value": selected.get("value"),
            "selected_units": selected.get("units"),
            "selected_source": selected.get("source"),
            "model_output": item.get("output"),
        }
    summary_path = args.output_dir / "episuite_summary.json"
    summary_path.write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"raw_result": str(raw_path), "summary": str(summary_path),
                      "properties": list(summary["properties"]), "module_errors": len(summary["errors"])}, indent=2))


if __name__ == "__main__":
    main()
