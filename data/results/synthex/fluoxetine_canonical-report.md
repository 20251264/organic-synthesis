# SynthEx × Solar Pro 4 결과 보고서

**물질**: `CNCCC(Oc1ccc(C(F)(F)F)cc1)c1ccccc1` (SMILES 지정)  
**SMILES**: `CNCCC(Oc1ccc(C(F)(F)F)cc1)c1ccccc1`  
**모델**: `solar-pro4` (provider: solar)  
**결과**: ❌ 실패 — 파이프라인 오류

## 실행 정보

- 시작: 2026-12-16T11:34:32.111145+00:00
- 종료: 2026-12-16T11:34:57.819439+00:00
- 소요: 25.7초
- 종료 코드: 2
- Run 디렉터리: `C:/Users/DS/organic-synthesis/synthex/runs/fluoxetine_canonical`
- 콘솔 로그: `C:/Users/DS/organic-synthesis/synthex/runs/fluoxetine_canonical-console.log`
- 명령: `C:\Users\DS\organic-synthesis\synthex\.venv\Scripts\python.exe -m synthex.cli plan CNCCC(Oc1ccc(C(F)(F)F)cc1)c1ccccc1 --config configs/synthex.solar.yml --output C:\Users\DS\organic-synthesis\synthex\runs\fluoxetine_canonical --target-id fluoxetine --model solar-pro4 --constraint Generate only complete retrosynthetic strategies for this racemic target. Account for every atom in each disconnection and continue from advanced intermediates to plausible purchasable or simple starting materials. Do not present condition-prediction or safety-review tasks as synthesis strategies. Keep the stereocenter unspecified. --strategy-count 2 --edit-rounds 1`

## 파이프라인 상태

- 현재 단계: `routes`
- 완료 단계: strategies
- Run ID: `fb5bba83860300bd`
- **실패 지점**: stage=`routes` category=`ValueError`
- **실패 메시지**: every item in stage 'routes' failed; first failure was ValueError: Route Builder exhausted 6 proposals for step 2: ValueError: step S2: execute_ops failed: Op [0] add_group: ValueError: fragment must contain exactly one `*` attachment atom; found 0 in 'Oc1ccc(C(F)(F)F)cc1'
  op_dict: {'op': 'add_group', 'map_idx': 6, 'fragment_smiles': 'Oc1ccc(C(F)(F)F)cc1', 'order': 1}
- LLM 사용량: calls=15, input=5603, output=3429, total=9032
- 단계별 시간: strategies=11.4s, routes=13.2s

## 생성된 전략 (strategies)

1. Strategy 1: Convergent Synthesis via Ether Formation
2. Disconnection: Ether bond between the benzylic oxygen and the cyclohexyl ring.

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
[20:34:52] Explicit valence for atom # 5 O, 3, is greater than permitted
[20:34:54] Explicit valence for atom # 5 O, 3, is greater than permitted
synthex: error: every item in stage 'routes' failed; first failure was ValueError: Route Builder exhausted 6 proposals for step 2: ValueError: step S2: execute_ops failed: Op [0] add_group: ValueError: fragment must contain exactly one `*` attachment atom; found 0 in 'Oc1ccc(C(F)(F)F)cc1'
  op_dict: {'op': 'add_group', 'map_idx': 6, 'fragment_smiles': 'Oc1ccc(C(F)(F)F)cc1', 'order': 1}
```

