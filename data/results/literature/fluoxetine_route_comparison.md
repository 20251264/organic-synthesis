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

## 종합

경로 예측은 fluoxetine의 핵심 결합 형성인 아릴 에터화와 전구체의 카보닐 환원을 포착했습니다. 조건 예측 2단계는 문헌의 p-fluoro/NaH/DMSO 경로와 맞지만, 문헌이 보고한 낮은 수율과 공정 위험 때문에 우선 경로로 권하기 어렵습니다. 보고서에서는 p-chloro 기반 특허 경로를 문헌 대안으로 병기하고, AI의 수율 모델 출력은 표준화 점수라 백분율 수율로 비교할 수 없다고 명시해야 합니다.

문헌 수율(87% 또는 90%)은 서로 다른 출발물질·조건·생성물 형태(염/자유 염기)에 대한 실험 보고값입니다. 각 단계의 AI 수율 예측값이나 전체 경로 수율로 대체해 쓰지 않습니다.
