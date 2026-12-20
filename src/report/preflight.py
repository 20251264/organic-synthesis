#!/usr/bin/env python3
"""Read-only preflight for a synthesis-report update.

This script never writes report/report.docx. It checks the skill, target input,
target originals, and the existing report, then prints PASS/WARN/FAIL lines.
"""

import argparse
import hashlib
import json
import sys
from datetime import datetime
from pathlib import Path

try:
    from rdkit import Chem
except Exception:
    Chem = None


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def canonical(smiles: str):
    if Chem is None:
        return None
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        return None
    return Chem.MolToSmiles(mol, canonical=True, isomericSmiles=True)


def main():
    parser = argparse.ArgumentParser(description="Read-only preflight for report regeneration.")
    parser.add_argument("--repo-root", default=".")
    parser.add_argument("--skill", default="skill/SKILL.md")
    parser.add_argument("--target-json", default=None)
    parser.add_argument("--target-dir", default=None)
    parser.add_argument("--target-name", default=None)
    parser.add_argument("--report", default="report/report.docx")
    parser.add_argument(
        "--backup-dir",
        default=None,
        help="Backup directory (default: <target-dir>/report/backups)",
    )
    parser.add_argument("--strict", action="store_true", help="Treat warnings as failures.")
    args = parser.parse_args()

    root = Path(args.repo_root).resolve()
    checks = []

    def check(status, name, detail=""):
        checks.append((status, name, detail))

    skill = root / args.skill
    if skill.is_file():
        check("PASS", "skill", f"{args.skill} ({skill.stat().st_size} bytes, sha256 {sha256(skill)[:12]})")
    else:
        check("FAIL", "skill", f"{args.skill} not found")

    report = root / args.report
    if report.is_file():
        mtime = datetime.fromtimestamp(report.stat().st_mtime).strftime("%Y-%m-%d %H:%M:%S")
        check("PASS", "report", f"{args.report} ({report.stat().st_size} bytes, mtime {mtime})")
    else:
        check("WARN", "report", f"{args.report} not found; it will be created")

    report_dir = report.parent
    if report_dir.is_dir():
        extras = sorted(
            item.name
            for item in report_dir.iterdir()
            if item.name != report.name and not item.name.startswith(".")
        )
        if extras:
            check(
                "WARN",
                "report-dir-extras",
                f"{report_dir.name}/ holds {len(extras)} other entr"
                f"{'y' if len(extras) == 1 else 'ies'} ({', '.join(extras)}); "
                "the renderer will delete those files, directories must be removed by hand",
            )
        else:
            check("PASS", "report-dir-extras", f"{report_dir.name}/ holds only the latest report")
    else:
        check("WARN", "report-dir-extras", f"{report_dir} not found; it will be created")

    backup_rel = args.backup_dir
    if backup_rel is None and args.target_dir:
        backup_rel = str(Path(args.target_dir) / "report" / "backups")
    if backup_rel is None:
        check("WARN", "backup-dir", "no --backup-dir and no --target-dir; backups were not checked")
    elif (root / backup_rel).is_dir():
        check("PASS", "backup-dir", backup_rel)
    else:
        check("WARN", "backup-dir", f"{backup_rel} not found; it will be created")

    target_json = root / args.target_json if args.target_json else None
    target_data = None
    if target_json is not None:
        if not target_json.is_file():
            check("FAIL", "target-json", f"{args.target_json} not found")
        else:
            try:
                target_data = json.loads(target_json.read_text(encoding="utf-8"))
                check("PASS", "target-json", f"{args.target_json} parsed")
            except Exception as exc:
                check("FAIL", "target-json", f"{args.target_json} parse error: {exc}")

            name = target_data.get("target_name") or args.target_name or "(unnamed)"
            smiles = target_data.get("target_smiles") or target_data.get("target_smiles_canonical")
            if not name or not smiles:
                check("FAIL", "target-identity", "target_name and target_smiles are required")
            else:
                check("PASS", "target-identity", f"{name}")
                canon = canonical(smiles)
                if Chem is None:
                    check(
                        "WARN",
                        "canonical-smiles",
                        f"RDKit is not installed; {smiles} was not verified. "
                        "Install rdkit to check the SMILES and the declared canonical form.",
                    )
                elif canon is None:
                    check("FAIL", "canonical-smiles", f"RDKit could not parse: {smiles}")
                else:
                    check("PASS", "canonical-smiles", canon)
                    declared = target_data.get("target_smiles_canonical")
                    if declared and declared != canon:
                        check("FAIL", "canonical-match", f"declared {declared} != computed {canon}")
                    for key in ("target_form", "stereochemistry", "source"):
                        if not target_data.get(key):
                            check("WARN", f"{key}", f"{args.target_json} is missing {key}")

    target_dir = root / args.target_dir if args.target_dir else None
    if target_dir is not None:
        if not target_dir.is_dir():
            check("FAIL", "target-dir", f"{args.target_dir} not found")
        else:
            check("PASS", "target-dir", args.target_dir)
            required = [
                "manifest.json",
                "input.json",
                "route/route_steps.json",
                "route/reaction_smiles.txt",
                "askcos_context/step1.json",
                "askcos_context/step2.json",
                "parrot/predictions.csv",
                "rxn_yields/predictions.json",
            ]
            for rel in required:
                if (target_dir / rel).is_file():
                    check("PASS", "required", rel)
                else:
                    check("FAIL", "required", f"missing {rel}")
            for rel in ("analysis_summary.md", "validation_summary.md"):
                if (target_dir / rel).is_file():
                    check("PASS", "analysis-note", rel)
                else:
                    check("WARN", "analysis-note", f"missing {rel}")
            for rel in (
                "episuite/episuite_summary.json",
                "discovery_studio/accessibility_metrics.json",
                "harness_comparison/comparison.md",
            ):
                if (target_dir / rel).is_file():
                    check("PASS", "optional-analysis", rel)
                else:
                    check("WARN", "optional-analysis", f"missing {rel}; omit or mark not provided")
    elif args.target_json and target_data:
        check("WARN", "target-dir", "no --target-dir; new-target originals were not checked")

    failures = [c for c in checks if c[0] == "FAIL"]
    warnings = [c for c in checks if c[0] == "WARN"]
    for status, name, detail in checks:
        print(f"[{status}] {name}: {detail}")
    print(f"\nPreflight: {len(checks) - len(failures) - len(warnings)} pass, "
          f"{len(warnings)} warning, {len(failures)} failure")

    if failures or (args.strict and warnings):
        sys.exit(1)
    print("Preflight complete.")


if __name__ == "__main__":
    main()
