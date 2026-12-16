# 플루옥세틴 경로 문헌 대조

## 예측 경로와 조건 모델 결과

AiZynthFinder는 다음 두 변환을 제안했습니다.

1. `CNCCC(=O)c1ccccc1` → `CNCCC(O)c1ccccc1` (아미노 케톤 환원)
2. `CNCCC(O)c1ccccc1` + `Fc1ccc(C(F)(F)F)cc1` → 라세미체 플루옥세틴 (aryl ether 결합 형성)

Parrot은 1단계에 NaBH₄/메탄올, 2단계에 NaH/DMSO를 상위 조건으로 제안했습니다. Parrot은 설정상 온도를 예측하지 않았고, 점수는 확률이 아닙니다.

## 문헌과의 비교

- 교육용 합성 보고는 3-dimethylaminopropiophenone을 NaBH₄로 환원한 뒤 p-chlorobenzotrifluoride와 SNAr 결합하는 유사한 합성 흐름을 보여줍니다. 다만 질소 치환 상태가 AI 경로의 N-methyl 기질과 다르고 NMP 중간체를 거쳐야 하므로, AI 1단계의 직접 수율 근거로 사용할 수 없습니다. [Perrine et al., J. Chem. Educ. 1998](https://chemistry.wilkes.edu/~trujillo/Integrated_Lab/Organic/Prozac/Prozac.pdf)
- 특허는 N-methyl 아미노 알코올과 p-fluorobenzotrifluoride를 NaH/DMSO로 반응시키는 기존 경로를 설명하며, fluoxetine hydrochloride 수율 63%를 언급합니다. 해당 조합의 취급 위험도 지적합니다. 따라서 Parrot의 2단계 조건은 선행 경로와 닮았지만, 조건을 그대로 최종 제안으로 채택하기에는 위험·공정상 한계가 있습니다. [WO1994000416A1, lines 118–121](https://patents.google.com/patent/WO1994000416A1/en)
- 같은 특허는 대안으로 p-chlorobenzotrifluoride를 이용한 결합을 제시합니다. KOH/DMSO, 100 °C, 10 h 조건의 Example 1은 fluoxetine hydrochloride를 87% 수율로 보고합니다. [WO1994000416A1, Example 1](https://patents.google.com/patent/WO1994000416A1/en)
- 다른 공정 특허의 예에서는 N-methyl 아미노 알코올을 p-chlorobenzotrifluoride와 t-BuOK/NMP에서 80 °C, 6 h 반응시켜 fluoxetine free base를 90% 수율로 얻었습니다. 이는 모델의 p-fluoro 출발물질과는 다른 문헌 기반 대안입니다. [US5166437A, Example 2](https://patents.google.com/patent/US5166437A/en)

## p-chloro 대안에 대한 조건·수율 모델 결과

같은 아미노 알코올에서 p-chlorobenzotrifluoride를 쓰는 반응을 추가로 두 조건 모델과 RXN Yields에 입력했다. leaving group을 바꾼 경로를 따로 평가해야 조건 추천과 수율 출력이 반응 입력에 따라 달라지는지, 문헌 대안과 어느 정도 맞는지 확인할 수 있기 때문이다.

| 모델 | 결과 | 문헌 비교 |
|---|---|---|
| Parrot | Top-1 NaH/DMF, Top-2 NaH/DMSO, Top-3 t-BuOK/DMSO; 온도 미제공 | t-BuOK 염기는 문헌 경로와 일치하지만, 문헌 용매는 NMP다. |
| ASKCOS Context | Top-1 NaH/DMSO, 340.68 K (67.53 °C); Top-3 t-BuOK/DMSO, 352.26 K (79.11 °C) | 문헌 p-chloro/KOH/DMSO 조건의 염기·용매 일부와 후보가 겹치며, t-BuOK/NMP 경로와는 염기만 일부 일치한다. |
| RXN Yields | z = -0.8438; 공개 전체 milligram 통계로 환산한 근사 34.36% | 특허의 87% (염산염) 또는 90% (자유 염기)와 큰 차이가 있다. 정확한 훈련 scaler가 아니고 모델 평가 R²도 낮아, 이 예측의 신뢰도 한계를 보여준다. |

Parrot 점수와 ASKCOS 점수는 모델별 ranking score이며 확률이나 수율이 아니다. 조건 추천은 실험 확인 없이 처방으로 채택하지 않는다. RXN Yields 수치는 정확한 훈련 분할 평균·표준편차가 아니라 공개 집계 통계 기반 근사치다.

## 종합

경로 예측은 fluoxetine의 핵심 결합 형성인 아릴 에터화와 전구체의 카보닐 환원을 포착했습니다. p-chloro 경로에서는 조건 추천 일부가 문헌 조건과 염기 또는 용매 면에서 겹쳤지만, RXN Yields 근사 출력은 특허 수율과 크게 달랐습니다. 따라서 현재 수율 모델은 대체 경로의 실험 수율 순위를 신뢰성 있게 정하지 못합니다. 문헌값은 경로 타당성 비교 기준으로 제시하되 AI 예측값과 분리합니다.

문헌 수율(87% 또는 90%)은 서로 다른 출발물질·조건·생성물 형태(염/자유 염기)에 대한 실험 보고값입니다. 각 단계의 AI 수율 예측값이나 전체 경로 수율로 대체해 쓰지 않습니다.
