#!/usr/bin/env python3
"""Check an authored manuscript for the readability rules in skill/SKILL.md.

Style rules in prose are easy to write and easy to ignore, so this measures
them instead. It reads the Markdown manuscript, reports what breaks, and
changes nothing: the report model fixes the text and runs it again.

Checks:
  paragraphs   over three sentences or over the character limit
  structure    a body section carried by paragraphs alone, with no table,
               figure or bullet list
  restated     prose reading more than two of the numbers its own section's
               table already gives
  caveats      the same disclaimer repeated after its first use
  opening      a section that starts on a table or figure, not a sentence
  repos        a model repository URL, which belongs in the skill, not here

Run from the repository root:
  python src/report/lint_manuscript.py --input <manuscript.md>
"""

import argparse
import re
import sys
from pathlib import Path

MAX_SENTENCES = 3
MAX_CHARS = 150

# Sections that carry the report's findings; front and back matter are exempt
# from the structure check.
EXEMPT = ("요약", "참고문헌")

# A clause boundary is a comma, a middle dot, or a period that is not between
# digits, so "66.03%" stays one token instead of splitting the clause.
CLAUSE_SPLIT = re.compile(r"(?<!\d)[.,·](?!\d)")
NEGATION = re.compile(r"아니다|아니라|않는다|못한다|보증하지|단정하지|추정값이")
CAVEAT_WORDS = (
    "수율", "구매 가능성", "재고", "실험", "문헌", "추정값", "측정값", "근사",
    "정책", "점수", "검증", "벤치마크", "보증", "전이상태", "속도", "용해",
    "상태", "순위", "확률",
)


def sentence_count(text: str) -> int:
    return len(re.findall(r"다[.!?]", text)) or 1


def caveat_clauses(text: str):
    """Clauses that state a limitation, split without breaking decimals."""
    for part in CLAUSE_SPLIT.split(text):
        part = part.strip()
        if len(part) >= 7 and NEGATION.search(part):
            yield part


def caveat_key(clause: str):
    """A caveat's identity: which subjects it denies, as a set.

    Two clauses count as the same caveat only when they share at least two
    subjects, so "is not a yield" and "is not an experiment" stay distinct.
    """
    words = frozenset(w for w in CAVEAT_WORDS if w in clause)
    return words if len(words) >= 2 else None


def parse(md: str):
    """Split the manuscript into sections of paragraphs, tables and figures."""
    sections, current = [], {"title": "(머리말)", "paras": [], "tables": [],
                             "figures": 0, "bullets": 0, "line": 0, "order": []}
    for n, raw in enumerate(md.split("\n"), 1):
        line = raw.strip()
        if raw.startswith("## "):
            sections.append(current)
            current = {"title": raw[3:].strip(), "paras": [], "tables": [],
                       "figures": 0, "bullets": 0, "line": n, "order": []}
        elif not line:
            continue
        elif line.startswith("|"):
            current["tables"].append(line)
            current["order"].append("table")
        elif line.startswith("!["):
            current["figures"] += 1
            current["order"].append("figure")
        elif line.startswith(("- ", "* ")) or re.match(r"^\d+\.\s", line):
            current["bullets"] += 1
        elif line.startswith(("#", ">")):
            continue
        else:
            current["paras"].append((n, line))
            current["order"].append("para")
    sections.append(current)
    return [s for s in sections if s["paras"] or s["tables"] or s["figures"]]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", required=True, help="Authored Markdown manuscript")
    parser.add_argument("--max-chars", type=int, default=MAX_CHARS)
    parser.add_argument("--strict", action="store_true",
                       help="Exit non-zero when anything is reported")
    args = parser.parse_args()

    path = Path(args.input)
    if not path.is_file():
        raise SystemExit(f"manuscript not found: {path}")
    md = path.read_text(encoding="utf-8")
    sections = parse(md)

    findings = []

    # 1. Paragraphs that run long.
    for sec in sections:
        for n, para in sec["paras"]:
            sents, chars = sentence_count(para), len(para)
            if sents > MAX_SENTENCES or chars > args.max_chars:
                findings.append(
                    f"[문단] {n}행 · {sents}문장 {chars}자 · {sec['title'][:22]}\n"
                    f"        {para[:60]}…"
                )

    # 2. Body sections with no table, figure or bullet to break up the prose.
    for sec in sections:
        if any(e in sec["title"] for e in EXEMPT) or not sec["paras"]:
            continue
        if not sec["tables"] and not sec["figures"] and not sec["bullets"]:
            findings.append(
                f"[구조] {sec['line']}행 · 표·그림·글머리표 없이 문단 "
                f"{len(sec['paras'])}개뿐 · {sec['title'][:30]}"
            )

    # 3. Numbers the section's own table already carries.
    for sec in sections:
        in_tables = set()
        for row in sec["tables"]:
            in_tables |= set(re.findall(r"-?\d+\.\d+", row))
        if not in_tables:
            continue
        for n, para in sec["paras"]:
            repeated = sorted({x for x in re.findall(r"-?\d+\.\d+", para) if x in in_tables})
            # Two values are how a comparison is written; a list of them is the
            # table read aloud.
            if len(repeated) > 2:
                findings.append(
                    f"[중복수치] {n}행 · 같은 절 표에 이미 있는 값 {len(repeated)}개: "
                    f"{', '.join(repeated[:6])} · {sec['title'][:22]}"
                )

    # 4. Disclaimers restated after their first use.
    seen, repeats = {}, []
    for sec in sections:
        for n, para in sec["paras"]:
            for clause in caveat_clauses(para):
                key = caveat_key(clause)
                if key is None:
                    continue
                if key in seen:
                    repeats.append((n, clause, seen[key]))
                else:
                    seen[key] = n
    for n, clause, first in repeats:
        where = "같은 문단에서 반복" if first == n else f"{first}행에서 이미 밝힘"
        findings.append(f"[면책반복] {n}행 · {where} · {clause[:52]}…")

    # 5. A section opening on a table or figure instead of a sentence.
    for sec in sections:
        if any(e in sec["title"] for e in EXEMPT) or not sec["order"]:
            continue
        if sec["order"][0] in ("table", "figure"):
            findings.append(
                f"[도입] {sec['line']}행 · 절이 "
                f"{'표로' if sec['order'][0] == 'table' else '그림으로'} 시작한다. "
                f"한 줄 설명을 먼저 둔다 · {sec['title'][:30]}"
            )

    # 6. Model repository URLs, which the skill carries instead.
    for n, raw in enumerate(md.split("\n"), 1):
        for host in ("github.com", "gitlab.com"):
            if host in raw and "20251264/organic-synthesis" not in raw:
                findings.append(
                    f"[저장소] {n}행 · 모델 저장소 주소는 보고서에 넣지 않는다 · "
                    f"{raw.strip()[:52]}…"
                )
                break

    prose = sum(len(p) for s in sections for _, p in s["paras"])
    tables = sum(len(r) for s in sections for r in s["tables"])
    figures = sum(s["figures"] for s in sections)

    for f in findings:
        print(f)
    print(f"\n산문 {prose}자 · 표 {tables}자 · 그림 {figures}장")
    print(f"지적 {len(findings)}건")
    if not findings:
        print("읽기 규칙 통과.")
    if findings and args.strict:
        sys.exit(1)


if __name__ == "__main__":
    main()
