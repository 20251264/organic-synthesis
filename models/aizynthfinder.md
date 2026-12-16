# AiZynthFinder: 모델과 실행 기록

## 모델 정보

- 저장소: [MolecularAI/aizynthfinder](https://github.com/MolecularAI/aizynthfinder)
- 설치 버전: `4.4.1`
- 로컬 소스 커밋: `21ff546d5f22331b078390a2f12dc04defc3f39c`
- 실행 환경: Conda `aizynth-course`
- Expansion policy: `uspto`; filter policy: `uspto`
- Stock: ZINC, 로컬 파일 `model_assets/aizynthfinder/zinc_stock.hdf5`
- 가중치와 템플릿은 외부 모델 자산이며 Git에는 포함하지 않습니다. `download_aizynth_assets.py`에 공식 다운로드 출처가 기록되어 있습니다.

## 라세미체 플루옥세틴 추론

- 입력: `data/inputs/fluoxetine.json`
- 원본 결과: `data/results/aizynthfinder/fluoxetine.json`
- 실행일: 2026-12-16
- 탐색 설정: 패키지 기본 설정 (100 iterations, 최대 6 transforms, 120초 제한)
- CLI 명령:

```powershell
conda run -n aizynth-course aizynthcli `
  --smiles "CNCCC(c1ccccc1)Oc1ccc(cc1)C(F)(F)F" `
  --config "<AIZYNTH_ASSETS>/config.yml" `
  --output "data/results/aizynthfinder/fluoxetine.json" `
  --log_to_file
```

실행 시 `<AIZYNTH_ASSETS>`는 `config.yml`과 정책 가중치·템플릿·stock 파일이 있는 로컬 폴더로 바꿉니다.

## 새 타깃 재현

일반 입력별 작업 폴더 생성, CLI 실행, solved route의 정방향 반응식 추출 및 구조 그림 생성 절차는 [`skill/WORKFLOW.md`](../skill/WORKFLOW.md)를 따른다. 관련 실행 코드는 `src/prepare_target.py`, `src/run_aizynthfinder.py`, `src/extract_aizynth_route.py`, `src/render_route.py`다. 실행에는 호환되는 정책·템플릿·stock 자산과 `config.yml`이 필요하며, 이 대형 자산은 Git 저장소에 포함되지 않는다.

## 결과 요약

AiZynthFinder는 해결 경로를 찾았습니다. 첫 번째 제안 경로는 2단계이며, 모델의 ZINC stock 기준으로 말단 출발물질 2개 모두 재고에 있는 것으로 판정됐습니다.

1. `CNCCC(=O)c1ccccc1` (N-methyl-3-amino-1-phenylpropan-1-one) → `CNCCC(O)c1ccccc1` (N-methyl-3-amino-1-phenylpropan-1-ol): 케톤 환원
2. `CNCCC(O)c1ccccc1` + `Fc1ccc(C(F)(F)F)cc1` (1-fluoro-4-(trifluoromethyl)benzene) → 라세미체 플루옥세틴: aryl ether 결합 형성

검색 통계: 100 iterations, 26.58초, 첫 해결까지 4.54초 (iteration 3), 방문 노드 505개, 총 route 109개 중 solved route 37개, 최고 state score 0.9940. 최고 점수와 route 수는 설정·정책에 의존하며 실험 성공 확률이 아닙니다.

저장된 결과에는 6개 후보가 있다. 이 중 하나는 N,N-dimethyl amino ketone에서 출발해 환원, p-fluoro O-arylation, N-demethylation을 거치는 3단계 경로다. 이 대안 경로의 각 단계도 Parrot, ASKCOS Context, RXN Yields에 입력해 보완 정보를 수집했다. 후보 중 일부는 동일한 전구체 조합을 공유하므로 6개를 모두 독립 합성 전략으로 세지 않는다.

## 해석 및 한계

- 이 결과는 반응 경로 예측입니다. 반응 조건과 단계별 수율은 제공하지 않습니다.
- `in_stock`은 ZINC 파일 내부 판정이며, 현재 공급·가격·실제 구매 가능성을 확인한 값이 아닙니다.
- USPTO 정책 기반 경로이므로 학습 분포와 템플릿 범위에 영향을 받습니다. 시작 물질의 화학적 타당성과 ether-forming 조건은 별도 문헌·모델 검토가 필요합니다.
- 라세미체 SMILES에는 입체화학 표기가 없으며, 이 결과만으로 거울상 조성이나 제조 재현성을 결론 내릴 수 없습니다.
- 수율이나 조건을 임의로 보충하지 않습니다. 대안 경로 모델 결과는 `data/results/literature/model_comparison.md`에서 기존 경로와 비교합니다.
