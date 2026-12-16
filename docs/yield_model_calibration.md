# 수율 모델 보정 및 분석 선택 근거

## 목표
모델의 숫자를 실제 의미가 있는 수율(%)로 해석할 수 있는지 검증하고, 보고서에서 AI 예측·문헌 수율·실험값을 분리한다. 수율 숫자를 단순히 채우기 위해 서로 다른 값의 단위를 혼합하면 모델 비교가 왜곡되므로 보정 단계가 필요하다.

## 선택한 대체 환산 방법: 전체 milligram 통계 사용

공식 Box 링크의 다운로드가 시작되지 않아, 공개된 RXN Yields 데이터 탐색 페이지의 전체 milligram 데이터 기술통계로 근사 환산한다. 해당 페이지는 전체 milligram 자료의 평균 56.841559%, 표준편차 26.642160%를 보고한다. 이는 체크포인트 훈련 분할의 통계가 아니므로 정밀 보정값이 아니라 근사 참고치다.

`yield_percent ≈ standardized_score × 26.642160 + 56.841559`

| 반응 단계 | 표준화 출력 | 근사 수율 | 해석 |
|---|---:|---:|---|
| 아미노 케톤 → 아미노 알코올 | 0.4875 | 69.83% | 전체 milligram 통계로 환산한 근사치 |
| 아미노 알코올 → 플루옥세틴 | -0.7264 | 37.49% | 전체 milligram 통계로 환산한 근사치 |

음수 표준화 점수는 훈련 평균보다 낮은 예측을 뜻한다. 위 역변환 추정치는 0–100% 범위 안에 있지만, 범위 안에 있다는 사실은 정확성을 보증하지 않는다. 보고서와 표에는 **근사 AI 예측**으로 표기하고, 문헌 수율이나 실험 수율과 구별한다.

## 정확한 보정 방법 (현재 미사용)

1. [공식 Box 공유 폴더](https://ibm.ent.box.com/v/uspto-yields-data)를 브라우저에서 엽니다.
2. 루트의 `milligram_train_random_split.tsv` (42,758,932 bytes)를 내려받습니다. 이 파일은 RXN Yields의 milligram 규모 무작위 훈련 분할입니다.
3. 파일을 `rxn_yields_src/data/uspto/milligram_train_random_split.tsv`에 둡니다. 모델 체크아웃과 훈련 데이터는 대용량·외부 자료이므로 Git에 올리지 않습니다.
4. 파일의 크기와 SHA-256을 확인한 뒤 scaler를 계산합니다.

```powershell
Get-Item rxn_yields_src/data/uspto/milligram_train_random_split.tsv | Select-Object Name,Length
Get-FileHash rxn_yields_src/data/uspto/milligram_train_random_split.tsv -Algorithm SHA256
conda run -n yields_py38 python src/extract_yield_scaler.py `
  --input rxn_yields_src/data/uspto/milligram_train_random_split.tsv `
  --output data/results/rxn_yields/scaler.json
```

계산된 scaler로 예측을 환산합니다.

```powershell
conda run -n yields_py38 python src/predict_yield.py `
  --checkpoint rxn_yields_src/trained_models/uspto/uspto_milligram_random_test_epochs_2_pretrained/checkpoint-30204-epoch-2 `
  --input data/inputs/fluoxetine_reactions.txt `
  --output data/results/rxn_yields/fluoxetine_yields_percent.json `
  --scaler-json data/results/rxn_yields/scaler.json
```
## 선택 근거와 한계

전체 통계를 사용한 이유는 다운로드 실패로 수율 결과가 점수 척도에만 남는 상황을 피하고, 모델 출력을 단위가 있는 참고값으로 해석하기 위해서다. 단, 전체 자료와 훈련 분할은 분포가 다를 수 있고 학습시 표준편차 계산 방식도 데이터 전처리에 의존한다. 그러므로 69.83%와 37.49%는 재현 가능한 정확한 훈련 분할 환산값이 아니며, 최종 실험 수율로 해석하지 않는다. 정확한 훈련 분할 파일을 확보하면 근사값을 대체한다.

정확한 scaler를 추출하는 명령과 공식 다운로드 안내는 아래에 남긴다.

```powershell
conda run -n yields_py38 python src/extract_yield_scaler.py `
  --input rxn_yields_src/data/uspto/milligram_train_random_split.tsv `
  --output data/results/rxn_yields/scaler.json
```

## DRFP 적용 이유와 조건

DRFP는 반응 SMILES를 고정 길이 fingerprint로 변환한다. 회귀기를 함께 학습해야 수율 예측 모델이 된다. 여러 반응을 같은 입력·라벨·분할로 학습하면 RXN Yields와 비교할 수 있어 교차 표현 방식의 보완성을 평가할 수 있다. 다만 현재 저장된 회귀기는 Buchwald–Hartwig 반응용이며 플루옥세틴 반응에 적용하면 도메인 외 추정이 된다. 저장된 체크포인트는 설치된 XGBoost와 직렬화 호환 오류도 보였다. 플루옥세틴 경로에 대한 DRFP 수율 예측은 현재 미실행/미제공으로 기록한다. USPTO milligram 학습 분할 확보 후 DRFP fingerprint + 회귀기를 동일 분할로 학습하고, 독립 test split 성능을 먼저 확인한 경우에만 보고한다.

## 이 선택들이 필요한 이유

- **동일 입력·동일 반응 단계:** 모델 차이와 입력 차이를 분리해 비교한다.
- **동일 학습 분할·정규화:** RXN Yields와 DRFP의 점수가 서로 다른 척도로 나오는 문제를 방지한다.
- **데이터 규모 구분:** 특허 데이터의 gram/milligram 수율 분포가 다르므로 같은 실험 맥락을 가진 분할을 사용한다.
- **독립 성능 지표:** R² 등 학습/검증 성능을 함께 제시해 예측값만 보고 성능을 단정하지 않는다. RXN Yields 체크포인트의 기존 R²는 약 0.19로 제한적이다.
- **근거와 예측의 분리:** 문헌의 실험 수율은 문헌 조건·염 형태·출발물질을 함께 기록하고, 다른 경로의 값을 AI 단계별 예측값으로 대신하지 않는다.

## 배점·보고서 연결

| 평가 항목 | 보고서 반영 | 필요한 근거 |
|---|---|---|
| 예측 정보 다양성 (30점) | 경로·조건·수율 모델의 단계별 결과 비교 | 모델명/버전, 반응 SMILES, 원본 출력, 미제공·실패 결과 |
| 가독성 (30점) | 구조 그림과 단계 번호, 간결한 조건·수율 표 | 목표물질 및 주요 중간체 구조 |
| 재현성 (20점) | 실제 작성 모델명·식별자와 skill, 실행 환경·설정 | 재현 명령, 체크포인트/데이터 출처 |
| 추가 분석 (20점) | 수행한 분석만 포함 | 동일 skill 하네스 비교, MOPAC, EPI Suite, 3D 분석 등의 입력·조건·해석 한계 |

각 주요 방법 선택에는 짧게 **무엇을 했는지, 왜 필요한지, 결과 해석에 어떤 영향을 주는지**를 적는다. 확인하지 않은 추가 분석이나 검증을 수행한 것처럼 쓰지 않는다.

