# rxn_yields: 모델 정보와 실행 기록

## 모델

- 저장소: [rxn4chemistry/rxn_yields](https://github.com/rxn4chemistry/rxn_yields)
- 로컬 소스 커밋: `d9e6b87ce1b881978490d68bfc00021e3b48127a`
- 사용 체크포인트: `uspto_milligram_random_test_epochs_2_pretrained/checkpoint-30204-epoch-2`
- 로컬 소스 경로: `rxn_yields_src/trained_models/uspto/`
- 환경: Conda `yields_py38`; CPU 추론
- 코드: `src/predict_yield.py`
- 입력: `data/inputs/fluoxetine_reactions.txt`
- 출력: `data/results/rxn_yields/fluoxetine_yields.json`

## 출력과 해석

| 단계 | 모델 출력 | 의미 |
|---|---:|---|
| 1. 아미노 케톤 → 아미노 알코올 | 0.4875 | 학습 라벨 표준화 점수 |
| 2. 아미노 알코올 + p-fluorobenzotrifluoride → fluoxetine | -0.7264 | 학습 라벨 표준화 점수 |

두 값은 백분율 수율이 아닙니다. 해당 체크포인트는 학습 라벨을 `(yield - training_mean) / training_std`로 표준화해 학습됐습니다. 현재 확보한 자료에는 이 훈련 세트의 평균과 표준편차가 없어 퍼센트 수율로 역변환할 수 없습니다. 따라서 결과를 실험 수율이나 수율 백분율로 보고하지 않습니다.

저장소의 체크포인트 평가 파일은 R² = 0.1945를 기록합니다. 이는 해당 평가 분할에서의 성능이며, 플루옥세틴 경로에서의 정확도 보증이 아닙니다. 현재 제공할 수 있는 수율 예측은 해석이 제한된 표준화 출력뿐입니다.

