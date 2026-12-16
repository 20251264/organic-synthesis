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

## 추가 경로 모델 비교: SynthEx

경로 다양성을 위해 LLM agent 기반 SynthEx/Solar Pro 4도 3회 실행했다. 최초 실행의 전략 중 2개는 그래프 연산 오류로 경로를 만들지 못했고, 나머지 1개는 중간체를 누락해 Critic의 blocking 판정을 받았다. 완결 경로만 제안하도록 제약을 바꾸고 canonical SMILES도 입력했지만, 두 재실행은 각각 중복 결합 및 잘못된 `add_group` attachment 때문에 Route Builder에서 실패했다. 그러므로 SynthEx는 유효한 fluoxetine 경로를 추가 제공하지 못했으며, 결과는 모델 실패/한계로 보고한다. 전체 기록: `models/synthex.md` 및 `data/results/synthex/`.

## AiZynthFinder의 별도 N,N-dimethyl route 후보

AiZynthFinder ranked output 중에는 N,N-dimethyl amino ketone 출발의 3단계 변형도 있다. 세 단계에 조건·수율 모델을 적용했다. RXN Yields의 근사값은 76.08%, 34.35%, 66.03%였지만 마지막 입력 reaction SMILES는 demethylation reagent와 coproduct가 빠져 있어 수율 해석에서 제외한다. 나머지 두 값도 exact training scaler가 아닌 aggregate-statistic 근사치다.

조건 모델은 1단계 환원에 NaBH₄/MeOH를 공통 제안했고, 2단계 arylation에 NaH/DMF 또는 NaH/DMSO를 제시했다. 3단계 N-demethylation 입력에 Parrot은 NH₃/MeOH, ASKCOS는 MeOH만 제안했으나 반응식 자체가 불완전하므로 조건 제안도 채택하지 않는다. 세 단계 결과 파일은 `data/results/parrot/fluoxetine_n_demethylation_route.csv`, `data/results/askcos_context/fluoxetine_n_demethylation_route.json`, `data/results/rxn_yields/fluoxetine_n_demethylation_route_approx.json`이다.

## 물질 변경 여부 점검

동일한 기본 AiZynthFinder 설정으로 aspirin과 acetaminophen은 각 한 단계에서 해결됐고, ibuprofen은 145개 검색 route 중 solved route가 없었다. Fluoxetine은 37/109 solved routes와 2단계 상위 경로를 보였다. 따라서 fluoxetine은 SyntheX의 실패에도 불구하고 다단계 비교·문헌 대안을 제공하는 과제 목표에 부합한다. Aspirin/acetaminophen은 단순 경로라 다양성이 줄고, RXN Yields의 aggregate-statistic 근사 출력도 다른 target에서 정확한 실험 수율로 바뀌지 않았다. 후보 스크리닝 근거는 `data/results/aizynthfinder/candidate_screening.md`에 기록했다.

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

- AiZynthFinder는 amino ketone 환원과 fluoroaryl ether 형성으로 이어지는 2단계 경로를 찾았고, 두 조건 모델은 핵심 O-arylation에서 NaH/DMSO를 함께 상위 조건으로 제안했다.
- 문헌 검토에서는 p-chloro 대안의 KOH/DMSO 및 t-BuOK/NMP 경로와 높은 특허 수율을 확인했다. p-chloro 입력의 조건 모델도 DMSO와 강염기 후보 일부를 제안해 문헌 비교의 실마리를 제공했다.
- RXN Yields는 경로별 수율 점수를 제공했지만, 환산값은 전체 데이터 통계를 사용한 근사치이고 특허 결과와도 불일치한다. 따라서 절대 수율을 확정하기보다 모델 출력과 문헌 실험값의 차이를 비교하는 자료로 활용한다.
- 우선 보고할 결과는 AiZynthFinder 주 경로와 조건 모델 비교, 그리고 p-chloro 문헌 대안이다. SynthEx 실패와 N-demethylation의 불완전 입력은 모델 한계 표에 간결하게 남긴다.

