#!/usr/bin/env python3
"""Render an authored Markdown report to report/report.docx with backup/verification."""

import argparse
import os
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path


def repo_root() -> Path:
    return Path(__file__).resolve().parents[4]


def skill_dir() -> Path:
    return Path(__file__).resolve().parents[1]


def main():
    parser = argparse.ArgumentParser(description="Render a report manuscript to DOCX with backup.")
    parser.add_argument("--input", required=True, help="Authored Markdown manuscript")
    parser.add_argument("--output", default="report/report.docx", help="Destination DOCX")
    parser.add_argument("--backup-dir", default=None, help="Backup directory (default: skill/backups)")
    args = parser.parse_args()

    repo = repo_root()
    skill = skill_dir()
    src = (repo / args.input).resolve() if not Path(args.input).is_absolute() else Path(args.input)
    dst = (repo / args.output).resolve() if not Path(args.output).is_absolute() else Path(args.output)
    backups = Path(args.backup_dir).resolve() if args.backup_dir else skill / "backups"
    converter = skill / "scripts" / "md_to_docx.py"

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
        if "Solar Mini 4.5" not in author or "solar-mini-4-5" not in author:
            raise SystemExit(f"Unexpected report author: {author!r}")
        if not (doc.core_properties.title or "").strip():
            raise SystemExit("Rendered DOCX has no title")

        os.replace(tmp, dst)
    finally:
        if tmp.exists():
            tmp.unlink()

    print(f"Rendered: {dst}")
    print(f"Paragraphs/tables: {len(doc.paragraphs)}/{len(doc.tables)}")
    print(f"Backup: {backup_path if backup_path else 'none (existing report not found)'}")


if __name__ == "__main__":
    main()
