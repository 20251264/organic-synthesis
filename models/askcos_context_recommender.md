# ASKCOS Context Recommender: 실행 기록

- 저장소: [mlpds_mit/askcosv2/context_recommender](https://gitlab.com/mlpds_mit/askcosv2/context_recommender)
- 로컬 커밋: `d3422bf7681d6dd62abec214ac2ddbb319d6031f`
- 실행 환경: Conda `context_recommender_py38`, CPU 서비스 `127.0.0.1:9901`
- 모델: v2 FP
- 입력: `data/inputs/fluoxetine_reactions.txt`
- 재현 코드: `src/run_askcos_conditions.py`
- 원본 결과: `data/results/askcos_context/step1.json`, `step2.json`
- temperature 출력 단위: Kelvin (원본 JSON에 유지)

## 상위 결과

| 단계 | 상위 조건 | 온도 | 모델 점수 |
|---|---|---:|---:|
| 1. amino ketone → amino alcohol | 메탄올만 제시 (환원제 미포함) | 332.83 K (59.68 °C) | 0.0206 |
| 1. 대안 | THF, LiAlH₄ | 290.20 K (17.05 °C) | 0.0134 |
| 2. amino alcohol + p-fluorobenzotrifluoride → fluoxetine | DMSO, NaH | 337.98 K (64.83 °C) | 0.0755 |
| 2. 대안 | DMSO, potassium hydroxide 후보 (`O[K]`) | 368.09 K (94.94 °C) | 0.0359 |

점수는 모델 ranking score이며 확률이나 수율이 아닙니다. reagent 목록, 제시량, temperature는 자동 추천 결과로 보존했으며 최적화된 실험 처방으로 간주하지 않습니다. 1단계 상위 조합은 환원제가 빠져 있어 반응에 사용할 완결된 조건으로 볼 수 없습니다.
