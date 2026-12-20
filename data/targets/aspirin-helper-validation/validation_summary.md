# New target helper validation: aspirin

## Purpose and scope

This run checks that the target-specific helpers connect input preparation to route prediction, condition/yield outputs, and report source files. Aspirin is a quick validation example, not a newly selected project target. Its one-step route does not validate multi-step route handling.

## Results

- Input SMILES validation and structure rendering: succeeded.
- AiZynthFinder: succeeded. The 100-iteration search found 36 solved routes among 46; the top route has one step, with salicylic acid and acetic anhydride both marked in the configured ZINC stock.
- Route extraction and rendering: succeeded. Created `route_steps.json`, `reaction_smiles.txt`, and `route.png`.
- ASKCOS Context Recommender: succeeded; returned five raw condition candidates.
- Parrot: succeeded; returned 15 raw condition candidates.
- RXN Yields: inference succeeded and returned standardized output `0.04022`. This is not a percentage, and applicability to this reaction was not established, so it must not be interpreted as a yield.
- Run manifest: model, environment, configuration, and status are recorded in `manifest.json`.

Condition models produced raw candidates that need chemical review. This run confirms the code and output-file flow, not the chemical validity of its predictions or experimental reproducibility. No report was generated; the files are available as report source materials.

## Issue found during execution

The first Parrot run failed at the save step because its output directory did not exist. After creating the directory at the target path, the rerun succeeded. The output directory must be created before launching Parrot with a relative path from its repository.

## Artifacts

- `input.json`, `target_structure.png`
- `aizynthfinder/routes.json`
- `route/route_steps.json`, `route/reaction_smiles.txt`, `route/route.png`
- `askcos_context/step1.json`, `askcos_context/manifest.json`
- `parrot/predictions.csv`
- `rxn_yields/predictions.json`
- `manifest.json`
