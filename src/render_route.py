"""Render a generic AiZynthFinder route_steps.json as a structure reaction scheme."""
from __future__ import annotations

import argparse
import json
from io import BytesIO
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont
from rdkit.Chem import Draw, rdChemReactions


def load_font(size: int):
    for candidate in ("C:/Windows/Fonts/malgun.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
        if Path(candidate).is_file():
            return ImageFont.truetype(candidate, size=size)
    return ImageFont.load_default()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, help="route_steps.json from extract_aizynth_route.py")
    parser.add_argument("--output", required=True, help="PNG output path")
    parser.add_argument("--width", type=int, default=1500)
    parser.add_argument("--row-height", type=int, default=370)
    args = parser.parse_args()

    route = json.loads(Path(args.input).read_text(encoding="utf-8"))
    steps = route.get("steps", [])
    if not steps:
        parser.error("route file contains no reaction steps")
    font = load_font(24)
    small_font = load_font(17)
    rows = []
    for step in steps:
        reaction = rdChemReactions.ReactionFromSmarts(step["reaction_smiles"], useSmiles=True)
        if reaction is None:
            raise ValueError(f"cannot parse reaction SMILES at step {step.get('step')}")
        molecule_count = reaction.GetNumReactantTemplates() + reaction.GetNumProductTemplates()
        cell_width = max(250, (args.width - 180) // max(1, molecule_count))
        panel = Draw.ReactionToImage(reaction, subImgSize=(cell_width, args.row_height - 90))
        if not isinstance(panel, Image.Image):
            panel = Image.open(BytesIO(panel)).convert("RGB")
        panel = panel.convert("RGB")
        row = Image.new("RGB", (args.width, args.row_height), "white")
        row.paste(panel, ((args.width - panel.width) // 2, 56))
        draw = ImageDraw.Draw(row)
        draw.text((24, 12), f"Step {step.get('step', '?')}", fill="#174a73", font=font)
        score = step.get("policy_probability")
        if score is not None:
            draw.text((args.width - 430, 20), f"AiZynthFinder policy score: {float(score):.4g} (not yield)",
                      fill="#444444", font=small_font)
        rows.append(row)

    canvas = Image.new("RGB", (args.width, len(rows) * args.row_height), "white")
    for index, row in enumerate(rows):
        canvas.paste(row, (0, index * args.row_height))
    output = Path(args.output)
    output.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(output, format="PNG", optimize=True)
    print(output)


if __name__ == "__main__":
    main()
