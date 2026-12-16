# 모델별 조건·수율 비교 (AiZynthFinder 경로)

## 경로

AiZynthFinder가 2단계 경로를 제안했습니다. 두 조건 모델과 수율 모델에는 같은 forward reaction SMILES를 입력했습니다.

## 합성 조건

| 단계 | Parrot top-1 | ASKCOS Context top-1 | 비교 |
|---|---|---|---|
| Amino ketone 환원 | NaBH₄ / MeOH | MeOH만 제시; 환원제 누락 | Parrot이 더 완결된 제안. ASKCOS top-4에는 LiAlH₄/THF가 있으나 저온 점수 제안이라 추가 검토 필요 |
| Aryl ether 결합 | NaH / DMSO | NaH / DMSO | 상위 조건 일치. Context 2순위는 DMSO와 KOH 후보, 약 95°C |

모델 점수는 서로 척도가 달라 직접 비교하지 않습니다. 온도를 반환하지 않은 Parrot 설정을 포함해 미제공 항목은 빈칸으로 둡니다.

## 문헌 대조

NaH/DMSO와 p-fluorobenzotrifluoride 조합은 특허에 보고된 과거 경로와 일치하지만, [WO1994000416A1](https://patents.google.com/patent/WO1994000416A1/en)는 해당 과거 경로를 hydrochloride 기준 63% 수율로 비교하며 안전상 문제도 지적합니다. 별도 특허의 [p-chloro 출발물질/KOH/DMSO 경로](https://patents.google.com/patent/WO1994000416A1/en)는 fluoxetine hydrochloride 87%를 보고하고, [다른 특허 예](https://patents.google.com/patent/US5166437A/en)는 p-chloro 출발물질/t-BuOK/NMP 조건에서 자유 염기 90%를 보고합니다. 이는 서로 다른 실험 경로의 문헌값입니다.

## 수율 예측

RXN Yields 모델은 각각 0.4875와 -0.7264를 출력했으나, 값은 표준화 회귀 점수입니다. 필요한 training mean/std가 없어 백분율 수율로 역변환하지 못했습니다. 현 단계에서는 단계별 AI 수율(%)이 미제공입니다.

DRFP의 체크포인트는 Buchwald–Hartwig 모델이며 플루옥세틴 반응에 적용할 수 없습니다. 현재 비교에서 수율 예측 모델 간 유효한 백분율 비교는 불가합니다.

## 결론

- 2단계 조건은 두 모델이 일치하지만, 문헌은 동일한 p-fluoro/NaH 조합의 수율·안전성 한계를 제시합니다.
- 문헌 기반 대안으로 p-chloro 반응물을 사용한 route를 추가 비교 대상으로 둡니다.
- 1단계 조건 예측은 모델 간 차이가 있고 ASKCOS 상위안에 환원제가 빠져 있습니다.
- 수율은 정확한 스케일링 자료 확보 전까지 AI 백분율값으로 보고하지 않습니다.

