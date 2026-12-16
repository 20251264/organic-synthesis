# SynthEx × Solar Pro 4 결과 보고서

**물질**: `CNCCC(c1ccccc1)Oc1ccc(cc1)C(F)(F)F` (SMILES 지정)  
**SMILES**: `CNCCC(c1ccccc1)Oc1ccc(cc1)C(F)(F)F`  
**모델**: `solar-pro4` (provider: solar)  
**결과**: ❌ 실패 — 파이프라인 오류

## 실행 정보

- 시작: 2026-12-16T11:33:00.285866+00:00
- 종료: 2026-12-16T11:33:18.665412+00:00
- 소요: 18.4초
- 종료 코드: 2
- Run 디렉터리: `C:/Users/DS/organic-synthesis/synthex/runs/fluoxetine_constrained`
- 콘솔 로그: `C:/Users/DS/organic-synthesis/synthex/runs/fluoxetine_constrained-console.log`
- 명령: `C:\Users\DS\organic-synthesis\synthex\.venv\Scripts\python.exe -m synthex.cli plan CNCCC(c1ccccc1)Oc1ccc(cc1)C(F)(F)F --config configs/synthex.solar.yml --output C:\Users\DS\organic-synthesis\synthex\runs\fluoxetine_constrained --target-id fluoxetine --model solar-pro4 --constraint Generate retrosynthetic routes only, not separate condition-prediction or safety-review strategies. The target is racemic fluoxetine free base with unspecified stereochemistry. Propose complete routes that account for every atom and continue beyond advanced intermediates to plausible simple starting materials. Do not claim a route is complete if it leaves an unexplained amino alcohol or aryl fragment. Clearly distinguish proposed precursors from reaction conditions. --strategy-count 3 --edit-rounds 2`

## 파이프라인 상태

- 현재 단계: `routes`
- 완료 단계: strategies
- Run ID: `eb3cc7f67050736d`
- **실패 지점**: stage=`routes` category=`ValueError`
- **실패 메시지**: every item in stage 'routes' failed; first failure was ValueError: Route Builder exhausted 6 proposals for step 1: ValueError: step S1: execute_ops failed: Op [0] add_bond: ValueError: bond already exists between atoms 11 and 12
  op_dict: {'op': 'add_bond', 'map_a': 12, 'map_b': 13, 'order': 1}
- LLM 사용량: calls=13, input=4193, output=2752, total=6945
- 단계별 시간: strategies=0.9s, routes=16.4s

## 생성된 전략 (strategies)

1. Strategy 1: Nucleophilic Aromatic Substitution (SNAr) on a Fluorinated Aryl Ether
2. Strategy 2: Reductive Amination of a Ketone Intermediate

## 산출물

- `manifest.json`: 있음
- `strategies.json`: 있음
- `routes.json`: 없음
- `routes.tree.json`: 없음
- `reviewed_routes.json`: 없음
- `reviewed_routes.tree.json`: 없음
- `analyses.json`: 없음
- `stitched_routes.json`: 없음

## 진단 로그 (stderr, 마지막 30줄)

```
[20:33:05] Can't kekulize mol.  Unkekulized atoms: 12 13 14 20 21
[20:33:05] Can't kekulize mol.  Unkekulized atoms: 12 13 14 20 21
[20:33:06] Explicit valence for atom # 11 O, 3, is greater than permitted
[20:33:16] Explicit valence for atom # 11 O, 3, is greater than permitted
synthex: error: every item in stage 'routes' failed; first failure was ValueError: Route Builder exhausted 6 proposals for step 1: ValueError: step S1: execute_ops failed: Op [0] add_bond: ValueError: bond already exists between atoms 11 and 12
  op_dict: {'op': 'add_bond', 'map_a': 12, 'map_b': 13, 'order': 1}
```

