---
name: Synthesis Report Update
description: When invoked, regenerate/update report/report.docx from skill/SKILL.md and the latest target sources. Use this skill to produce the report, not just describe it.
---

# Synthesis Report Update

## When to use

- When this skill is invoked/loaded for a report update, treat it as the update request and run the workflow. Do not merely summarize the skill.
- If the user pastes a SKILL.md without invoking this skill and does not ask for a report update, ask whether to run it.
- Do not regenerate on unrelated messages.

Example triggers:

```text
@synthesis-report-update 플루옥세틴 보고서를 최신 원본으로 갱신해 주세요.
@synthesis-report-update data/targets/<target-slug>/input.json 기준으로 보고서를 갱신해 주세요.
```

## Authority and model rule

- `skill/SKILL.md` is the authoritative report-writing and execution workflow.
- This skill adds OpenCode update/output mechanics. If they conflict, `skill/SKILL.md` wins for report content, model authoring, and limitations.
- The report model is **Solar Mini 4.5 (`solar-mini-4-5`)**. The model must write the report body. Scripts may check and format; they must not compose or edit the body.
- Do not claim a model run or experiment that did not happen.

## Targets

- Current default: racemic fluoxetine (free base, unspecified stereochemistry), canonical isomeric SMILES `CNCCC(Oc1ccc(C(F)(F)F)cc1)c1ccccc1`.
- New target: use only `data/targets/<target-slug>/manifest.json` and that target's original results. Do not reuse fluoxetine results unless the canonical isomeric SMILES exactly matches.
- If inputs/models are missing, write a partial report with `미실행`/`미제공` and the required assets. Never fabricate predictions.
- If the target SMILES/name is ambiguous or inconsistent, stop and report the discrepancy; do not silently correct it.

## Workflow

1. **Preflight**

   Run from the repository root:

   ```powershell
   python .opencode/skills/synthesis-report-update/scripts/preflight.py --target-json data/targets/fluoxetine-multistep-validation/input.json --target-dir data/targets/fluoxetine-multistep-validation --report report/report.docx
   ```

   - `FAIL`: stop and report the blocker.
   - `WARN`: record it and proceed only if a partial/draft report is acceptable.
   - Back up the current `report/report.docx` to `.opencode/skills/synthesis-report-update/backups/report_YYYY-MM-DD_HHMM.docx` before overwriting.

2. **Gather sources**

   - Fluoxetine: read `data/targets/fluoxetine-multistep-validation/manifest.json`, `analysis_summary.md`, `validation_summary.md`, `input.json`, `route/route_steps.json`, `route/reaction_smiles.txt`, `askcos_context/step1.json`, `askcos_context/step2.json`, `parrot/predictions.csv`, `rxn_yields/predictions.json`, `episuite/`, `discovery_studio/`, and `harness_comparison/`. Then read `data/results/literature/model_comparison.md`, `data/results/literature/fluoxetine_route_comparison.md`, `data/results/aizynthfinder/candidate_screening.md`, `data/results/mopac/summary.json`, and the relevant `models/*.md`. Use `skill/SKILL.md` for the yield-scaling and MOPAC interpretation rules; no separate docs/ files are needed.
   - New target: read only that target's manifest/originals. Use literature/model docs only as general method references; do not use fluoxetine-specific numbers as that target's evidence.
   - If a model was not run or its output is missing, record `not_run`/`not_provided` and the required asset. Do not fill the gap.

3. **Author**

   - As Solar Mini 4.5, write `.opencode/skills/synthesis-report-update/current/<target-slug>/report_YYYY-MM-DD.md`. For fluoxetine, start from `current/fluoxetine-multistep-validation/report_2026-12-21.md` and update it rather than creating an unrelated draft.
   - Follow `skill/SKILL.md`: required sections, 5–7 page target (max 20), tables/figures, predictions vs literature vs calculations vs experiments, report-model notation, and no local paths/commands/token totals in the body.
   - Include current validation/additional-analysis results only if they exist; otherwise mark them not provided.

4. **Render**

   Run:

   ```powershell
   python .opencode/skills/synthesis-report-update/scripts/render_report.py --input .opencode/skills/synthesis-report-update/current/<target-slug>/report_YYYY-MM-DD.md --output report/report.docx
   ```

   The renderer enforces the Solar Mini 4.5 model line and converts Markdown to DOCX. It does not edit content.

   - The destination is always `report/report.docx`. Never render to a dated or alternative filename, and never write a draft, PDF or copy into `report/`.
   - After a successful render the renderer sweeps `report/`: every other file there is deleted, so only the newest report remains. Pass `--keep-extras` only if a sweep must be skipped, and say so in the response.
   - A directory inside `report/` is reported but not moved; remove it by hand.

5. **Verify**

   - Confirm the DOCX opens, page count is ≤ 20, images/tables are present, key numbers match the manuscript/manifest, and author metadata is Solar Mini 4.5.
   - Confirm `report/` holds exactly one file, `report.docx`.
   - If verification fails, restore the backup and do not leave a partial report in `report/report.docx`.

6. **Record**

   - Write/append `.opencode/skills/synthesis-report-update/current/<target-slug>/manifest.json` with: skill path/hash, target name/SMILES/form/stereo/source, input/output files, model statuses (`succeeded`/`failed`/`not_run`/`not_provided`), renderer/version, date, and caveats.

7. **Publish to GitHub**

   - If `origin` is `https://github.com/20251264/organic-synthesis.git`, stage only `report/report.docx` and the current target's manuscript/manifest under `.opencode/skills/synthesis-report-update/current/<target-slug>/`.
   - Commit and push to the current branch after successful DOCX verification. Never stage unrelated user changes. If authentication or push fails, keep the verified local report and report the push failure clearly.

8. **Respond**

   - State the report path, page count, key results, and limitations/not-run items.
   - Do not claim experiments or model runs that did not happen.

## Output contract

- `report/report.docx` — the only report; the filename is fixed and the old file is replaced in place.
- `.opencode/skills/synthesis-report-update/current/<target-slug>/report_YYYY-MM-DD.md` — editable manuscript.
- `.opencode/skills/synthesis-report-update/current/<target-slug>/manifest.json` — run metadata.
- `.opencode/skills/synthesis-report-update/backups/` — prior report backups.
- `report/` must contain only the latest report file. The renderer enforces this by deleting anything else in that folder.

## Safety

- Never overwrite `report/report.docx` without a backup and a successful render/verification.
- Never reuse another target's results for this target.
- Never invent model outputs, literature values, or experimental results.
- If the skill and sources disagree, stop and report the discrepancy.
