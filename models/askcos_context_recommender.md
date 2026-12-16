# ASKCOS Context Recommender: 실행 기록

- 저장소: [mlpds_mit/askcosv2/context_recommender](https://gitlab.com/mlpds_mit/askcosv2/context_recommender)
- 로컬 커밋: `d3422bf7681d6dd62abec214ac2ddbb319d6031f`
- 실행 환경: Conda `context_recommender_py38`, CPU 서비스 `127.0.0.1:9901`
- 모델: v2 FP
- 입력: `data/inputs/fluoxetine_reactions.txt`
- 재현 코드: `src/run_askcos_conditions.py`
- 원본 결과: `data/results/askcos_context/step1.json`, `step2.json`
- temperature 출력 단위: Kelvin (원본 JSON에 유지)

새 타깃은 단계별 forward reaction SMILES를 입력으로 사용한다. 실행 방법은 [`skill/WORKFLOW.md`](../skill/WORKFLOW.md)이며 `src/run_askcos_conditions.py`가 임의 반응식 입력과 출력 폴더를 받는다. Context Recommender 서비스와 가중치가 실행 중이어야 한다. 기본 endpoint는 `http://127.0.0.1:9901/api/v2/condition/FP`이고 `--endpoint`로 변경할 수 있다.

## 상위 결과

| 단계 | 상위 조건 | 온도 | 모델 점수 |
|---|---|---:|---:|
| 1. amino ketone → amino alcohol | 메탄올만 제시 (환원제 미포함) | 332.83 K (59.68 °C) | 0.0206 |
| 1. 대안 | THF, LiAlH₄ | 290.20 K (17.05 °C) | 0.0134 |
| 2. amino alcohol + p-fluorobenzotrifluoride → fluoxetine | DMSO, NaH | 337.98 K (64.83 °C) | 0.0755 |
| 2. 대안 | DMSO, potassium hydroxide 후보 (`O[K]`) | 368.09 K (94.94 °C) | 0.0359 |

점수는 모델 ranking score이며 확률이나 수율이 아닙니다. reagent 목록, 제시량, temperature는 자동 추천 결과로 보존했으며 최적화된 실험 처방으로 간주하지 않습니다. 1단계 상위 조합은 환원제가 빠져 있어 반응에 사용할 완결된 조건으로 볼 수 없습니다.

## p-chloro 문헌 대안 입력

입력: `CNCCC(O)c1ccccc1.Clc1ccc(C(F)(F)F)cc1>>CNCCC(Oc1ccc(C(F)(F)F)cc1)c1ccccc1`

결과 파일: `data/results/askcos_context/fluoxetine_p_chloro.json`

Top-1은 DMSO/NaH, 340.68 K (67.53 °C)이며, Top-3는 DMSO/t-BuOK, 352.26 K (79.11 °C)다. 특허의 KOH/DMSO 고온 조건과 t-BuOK/NMP 조건을 각각 직접 재현하지는 않지만, 염기·용매 후보 일부와 온도 범위를 비교할 근거를 제공한다. 모델의 조건 추천은 실행 처방이나 수율 보증이 아니다.

## N,N-dimethyl 대안 경로

세 반응의 top-5 원본은 `data/results/askcos_context/fluoxetine_n_demethylation_route.json`에 있다. Top-1은 (1) EtOH/NaBH₄, 273.39 K (0.24 °C), (2) DMSO/NaH, 331.89 K (58.74 °C), (3) MeOH만 제시, 334.36 K (61.21 °C)다. 첫 단계 온도는 화학적으로 재검토가 필요하다. 세 번째 입력에는 N-demethylation 시약과 부산물이 없으므로 추천값을 실험 조건으로 해석하지 않는다.
