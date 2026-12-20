#!/usr/bin/env python3
"""Render an authored Markdown report to report/report.docx with backup/verification.

After a successful render the destination folder is swept so that only the newest
report remains: any other file there is deleted.
"""

import argparse
import os
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path


# Keep in step with REPORT_MODELS in md_to_docx.py.
REPORT_MODELS = (
    ("Solar Pro 4", "solar-pro4"),
    ("Solar Mini 4.5", "solar-mini-4-5"),
)


def repo_root() -> Path:
    return Path(__file__).resolve().parents[2]


def sweep_report_dir(dst: Path):
    """Delete every file in dst's folder except dst itself.

    The report folder must hold only the latest report, so stray drafts, PDFs
    and dated copies are removed. Directories are left in place and reported.
    """
    removed = []
    for item in sorted(dst.parent.iterdir()):
        if item == dst or item.name.startswith("."):
            continue
        if item.is_dir():
            removed.append((item, False))
            continue
        item.unlink()
        removed.append((item, True))
    return removed


def main():
    parser = argparse.ArgumentParser(description="Render a report manuscript to DOCX with backup.")
    parser.add_argument("--input", required=True, help="Authored Markdown manuscript")
    parser.add_argument("--output", default="report/report.docx", help="Destination DOCX")
    parser.add_argument(
        "--backup-dir",
        default=None,
        help="Backup directory (default: a backups/ folder beside the manuscript)",
    )
    parser.add_argument(
        "--keep-extras",
        action="store_true",
        help="Do not sweep other files out of the report folder (default: delete them).",
    )
    args = parser.parse_args()

    repo = repo_root()
    src = (repo / args.input).resolve() if not Path(args.input).is_absolute() else Path(args.input)
    dst = (repo / args.output).resolve() if not Path(args.output).is_absolute() else Path(args.output)
    backups = Path(args.backup_dir).resolve() if args.backup_dir else src.parent / "backups"
    converter = Path(__file__).resolve().parent / "md_to_docx.py"

    if not src.is_file():
        raise SystemExit(f"Input manuscript not found: {src}")
    if not converter.is_file():
        raise SystemExit(f"Renderer not found: {converter}")

    dst.parent.mkdir(parents=True, exist_ok=True)
    backups.mkdir(parents=True, exist_ok=True)

    backup_path = None
    if dst.is_file():
        stamp = datetime.now().strftime("%Y-%m-%d_%H%M%S")
        backup_path = backups / f"report_{stamp}.docx"
        n = 1
        while backup_path.exists():
            backup_path = backups / f"report_{stamp}_{n}.docx"
            n += 1
        shutil.copy2(dst, backup_path)

    tmp = dst.with_name(dst.name + ".tmp")
    if tmp.exists():
        tmp.unlink()

    try:
        subprocess.run(
            [sys.executable, str(converter), "--input", str(src), "--output", str(tmp)],
            cwd=repo,
            check=True,
        )

        from docx import Document

        doc = Document(tmp)
        if not doc.paragraphs:
            raise SystemExit("Rendered DOCX has no paragraphs")
        if len(doc.tables) == 0:
            raise SystemExit("Rendered DOCX has no tables")
        author = doc.core_properties.author or ""
        if not any(name in author and ident in author for name, ident in REPORT_MODELS):
            allowed = " or ".join(f"{name} ({ident})" for name, ident in REPORT_MODELS)
            raise SystemExit(f"Unexpected report author: {author!r}; expected {allowed}")
        if not (doc.core_properties.title or "").strip():
            raise SystemExit("Rendered DOCX has no title")

        os.replace(tmp, dst)
    finally:
        if tmp.exists():
            tmp.unlink()

    print(f"Rendered: {dst}")
    print(f"Paragraphs/tables: {len(doc.paragraphs)}/{len(doc.tables)}")
    print(f"Backup: {backup_path if backup_path else 'none (existing report not found)'}")

    if args.keep_extras:
        print("Sweep: skipped (--keep-extras)")
    else:
        removed = sweep_report_dir(dst)
        if not removed:
            print(f"Sweep: {dst.parent} already holds only {dst.name}")
        for item, deleted in removed:
            if deleted:
                print(f"Sweep: deleted {item.name}")
            else:
                print(f"Sweep: left directory in place, remove it manually: {item}")


if __name__ == "__main__":
    main()
