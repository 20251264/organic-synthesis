# 모델별 조건·수율 비교 (AiZynthFinder 경로)

## 경로

AiZynthFinder가 2단계 경로를 제안했습니다. 두 조건 모델과 수율 모델에는 같은 forward reaction SMILES를 입력했습니다.

## p-chloro 대체 경로 검토

문헌에 더 높은 수율의 p-chloro O-아릴화 경로가 있으므로, 같은 아미노 알코올에서 p-chlorobenzotrifluoride를 쓰는 반응을 추가 입력했다. 경로를 달리해 수율 모델의 판단이 바뀌는지 확인하고, 모델 조건을 문헌 조건과 비교하기 위한 것이다.

| 모델 | 상위 조건/출력 | 비교 해석 |
|---|---|---|
| Parrot | NaH/DMF; 2위 NaH/DMSO; 3위 t-BuOK/DMSO | t-BuOK 염기는 문헌 대안과 겹치나 NMP 용매는 상위안에 없음. 온도 미제공 |
| ASKCOS Context | DMSO/NaH, 340.68 K (67.53 °C); 3위 DMSO/t-BuOK, 352.26 K (79.11 °C) | 특허의 염기·용매 조건과 일부 후보가 겹침. 모델 온도는 문헌 조건과 다를 수 있음 |
| RXN Yields | z = -0.8438; 전체 통계 기반 근사 34.36% | 특허 수율 87–90%와 불일치. 근사 환산 및 낮은 평가 성능(R² 0.1945) 때문에 이를 모델 한계 사례로 취급 |

## 합성 조건

| 단계 | Parrot top-1 | ASKCOS Context top-1 | 비교 |
|---|---|---|---|
| Amino ketone 환원 | NaBH₄ / MeOH | MeOH만 제시; 환원제 누락 | Parrot이 더 완결된 제안. ASKCOS top-4에는 LiAlH₄/THF가 있으나 저온 점수 제안이라 추가 검토 필요 |
| Aryl ether 결합 | NaH / DMSO | NaH / DMSO | 상위 조건 일치. Context 2순위는 DMSO와 KOH 후보, 약 95°C |

모델 점수는 서로 척도가 달라 직접 비교하지 않습니다. 온도를 반환하지 않은 Parrot 설정을 포함해 미제공 항목은 빈칸으로 둡니다.

## 문헌 대조

NaH/DMSO와 p-fluorobenzotrifluoride 조합은 특허에 보고된 과거 경로와 일치하지만, [WO1994000416A1](https://patents.google.com/patent/WO1994000416A1/en)는 해당 과거 경로를 hydrochloride 기준 63% 수율로 비교하며 안전상 문제도 지적합니다. 별도 특허의 [p-chloro 출발물질/KOH/DMSO 경로](https://patents.google.com/patent/WO1994000416A1/en)는 fluoxetine hydrochloride 87%를 보고하고, [다른 특허 예](https://patents.google.com/patent/US5166437A/en)는 p-chloro 출발물질/t-BuOK/NMP 조건에서 자유 염기 90%를 보고합니다. 이는 서로 다른 실험 경로의 문헌값입니다.

## 수율 예측

RXN Yields는 표준화 점수 0.4875와 -0.7264를 출력했습니다. 정확한 훈련 분할 파일 다운로드가 되지 않아, 공개된 전체 milligram 통계로 근사 역변환한 값은 각각 69.83%, 37.49%입니다. 훈련 분할과 통계 범위가 달라 근사 AI 예측으로만 취급하며, 문헌·실험 수율과 구별합니다.

DRFP의 체크포인트는 Buchwald–Hartwig 모델이며 플루옥세틴 반응에 적용할 수 없습니다. 따라서 현재 RXN Yields의 근사 수율 외에 직접 비교 가능한 플루옥세틴 수율 모델 결과는 없습니다.

## 결론

- 2단계 조건은 두 모델이 일치하지만, 문헌은 동일한 p-fluoro/NaH 조합의 수율·안전성 한계를 제시합니다.
- 문헌 기반 대안으로 p-chloro 반응물을 사용한 route를 추가 비교 대상으로 둡니다.
- 1단계 조건 예측은 모델 간 차이가 있고 ASKCOS 상위안에 환원제가 빠져 있습니다.
- 수율은 공개 전체 통계 기반 근사 AI 예측으로만 제시하며, 훈련 분할 통계를 확보하면 갱신합니다.

