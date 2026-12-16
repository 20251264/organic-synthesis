from pathlib import Path
import json
import requests

root = Path.cwd()
rxns = [line.strip() for line in (root / 'data/inputs/fluoxetine_reactions.txt').read_text().splitlines() if line.strip()]
out = root / 'data/results/askcos_context'
out.mkdir(parents=True, exist_ok=True)
for idx, rxn in enumerate(rxns, 1):
    response = requests.post(
        'http://127.0.0.1:9901/api/v2/condition/FP',
        json={'smiles': rxn, 'n_conditions': 5}, timeout=180
    )
    response.raise_for_status()
    data = response.json()
    (out / f'step{idx}.json').write_text(json.dumps(data, indent=2), encoding='utf-8')
    print(f'STEP {idx}')
    print(json.dumps(data, indent=2))
