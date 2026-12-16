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

| 단계 | 표준화 출력 | 근사 수율 |
|---|---:|---|
| 1. 아미노 케톤 → 아미노 알코올 | 0.4875 | 69.83% |
| 2. 아미노 알코올 + p-fluorobenzotrifluoride → fluoxetine | -0.7264 | 37.49% |

근사 수율은 공개된 전체 milligram 자료의 평균(56.841559%)과 표준편차(26.642160%)를 이용해 표준화 점수를 역변환한 값이다. 체크포인트가 사용한 정확한 훈련 분할 통계는 아니므로 보고서에서는 근사 AI 예측으로 표시한다. 실험 수율이나 문헌 수율이 아니다. 입력 점수와 통계, 한계는 `data/results/rxn_yields/fluoxetine_yields_approx.json`에 기록했다.

저장소의 체크포인트 평가 파일은 R² = 0.1945를 기록합니다. 이는 해당 평가 분할에서의 성능이며, 플루옥세틴 경로에서의 정확도 보증이 아닙니다. 현재 제공할 수 있는 수율 예측은 해석이 제한된 표준화 출력뿐입니다.

