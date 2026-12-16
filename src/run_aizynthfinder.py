"""Run AiZynthFinder for a target using an installed CLI and local model config."""
from __future__ import annotations

import argparse
import shutil
import subprocess
from pathlib import Path


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--smiles", required=True)
    parser.add_argument("--config", required=True, help="AiZynthFinder config.yml with available policies and stock")
    parser.add_argument("--output", required=True, help="Route JSON output path")
    parser.add_argument("--cli", default="aizynthcli")
    args = parser.parse_args()

    executable = shutil.which(args.cli)
    if executable is None:
        parser.error(f"AiZynthFinder CLI not found: {args.cli}; activate the environment containing AiZynthFinder")
    config, output = Path(args.config).resolve(), Path(args.output).resolve()
    if not config.is_file():
        parser.error(f"config file does not exist: {config}")
    output.parent.mkdir(parents=True, exist_ok=True)
    command = [executable, "--smiles", args.smiles, "--config", str(config), "--output", str(output), "--log_to_file"]
    # Run beside the config so any relative policy/stock paths keep resolving.
    subprocess.run(command, check=True, cwd=config.parent)
    if not output.is_file():
        raise RuntimeError(f"AiZynthFinder finished without creating the requested output: {output}")


if __name__ == "__main__":
    main()
