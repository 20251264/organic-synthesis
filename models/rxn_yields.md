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

`src/predict_yield.py`는 타깃에 관계없이 한 줄에 하나씩 forward reaction SMILES를 담은 파일을 받는다. 일반 실행 예시는 [`skill/WORKFLOW.md`](../skill/WORKFLOW.md)에 있다. 정확한 훈련 scaler가 없으면 표준화 회귀 출력만 기록하며, 다른 공개 통계로 환산할 때는 근사치로 분류한다.

## 출력과 해석

| 단계 | 표준화 출력 | 근사 수율 |
|---|---:|---|
| 1. 아미노 케톤 → 아미노 알코올 | 0.4875 | 69.83% |
| 2. 아미노 알코올 + p-fluorobenzotrifluoride → fluoxetine | -0.7264 | 37.49% |

근사 수율은 공개된 전체 milligram 자료의 평균(56.841559%)과 표준편차(26.642160%)를 이용해 표준화 점수를 역변환한 값이다. 체크포인트가 사용한 정확한 훈련 분할 통계는 아니므로 보고서에서는 근사 AI 예측으로 표시한다. 실험 수율이나 문헌 수율이 아니다. 입력 점수와 통계, 한계는 `data/results/rxn_yields/fluoxetine_yields_approx.json`에 기록했다.

저장소의 체크포인트 평가 파일은 R² = 0.1945를 기록합니다. 이는 해당 평가 분할에서의 성능이며, 플루옥세틴 경로에서의 정확도 보증이 아닙니다. 현재 제공할 수 있는 수율 예측은 해석이 제한된 표준화 출력뿐입니다.

## p-chloro 문헌 대안 반응 예측

아릴 할라이드를 p-fluoro에서 p-chloro로 바꾼 O-아릴화 단계도 같은 milligram 체크포인트로 추론했다. 단일 반응 입력은 처음에 결과가 0차원 배열로 반환되어 코드가 실패했으며, `src/predict_yield.py`에서 결과를 1차원 배열로 정규화해 단일·복수 입력을 처리하도록 수정했다.

| 표준화 출력 | 공개 전체 milligram 통계 기반 근사 수율 |
|---:|---:|
| -0.8438 | 34.36% |

이는 훈련 분할의 scaler가 아닌 전체 자료 통계로 환산한 근사치이며, 실험값이 아니다. p-chloro 관련 특허는 서로 다른 조건에서 염산염 87% 또는 자유 염기 90%를 보고하므로, 이 모델의 낮은 출력은 특허 실험값과 어긋난다. 이를 반응이 나쁘다는 증거로 해석하지 않고, 이 체크포인트의 분자·조건별 예측이 신뢰할 만하지 않을 수 있음을 보여주는 사례로 기록한다. 원점수는 `data/results/rxn_yields/fluoxetine_p_chloro_yield_score.json`에 있다.

## N,N-dimethyl 경로 후보의 점수

동일 체크포인트가 내놓은 표준화 점수와 전체 milligram 통계 기반 근사치는 환원 단계 `0.7222` / `76.08%`, O-arylation `-0.8442` / `34.35%`, N-demethylation 형식 입력 `0.3448` / `66.03%`다. 이는 모두 정확한 training-split scaler로 환산한 값이 아니다. 세 번째 반응식은 분해 시약 및 부산물을 포함하지 않은 불완전한 식이므로 해당 점수는 화학적 수율 예측으로 해석할 수 없다. 원점수는 `data/results/rxn_yields/fluoxetine_n_demethylation_route_score.json`에 있다.

