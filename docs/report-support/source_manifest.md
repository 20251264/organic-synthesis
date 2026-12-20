# Solar Mini 4.5 보고서 입력 자료

이 문서는 최신 중간 보고서 생성 시 읽을 자료를 안내한다. Skill의 지침을 먼저 읽고, 아래 순서대로 통합 기록과 모델별 근거를 확인한다.

## 보고서 핵심 결과

| 파일 | 사용 목적 |
|---|---|
| `data/results/literature/model_comparison.md` | 주 경로, 단계별 조건·근사 수율, p-chloro 대안, SynthEx 및 N,N-dimethyl 경로 비교를 통합 |
| `data/results/literature/fluoxetine_route_comparison.md` | AI 경로와 실제 특허 경로·문헌 수율 비교 |
| `data/results/aizynthfinder/candidate_screening.md` | Fluoxetine을 유지한 이유와 aspirin, acetaminophen, ibuprofen 간 빠른 비교 |
| `docs/yield_model_calibration.md` | 69.83%, 37.49%, 34.36%의 근사 환산식·출처·범위 한계 |
| `docs/mopac_analysis.md` | 추가 분석: 7개 구조의 PM7 계산 결과와 해석 한계 |
| `docs/example_report_review.md` | 교수님 예시 보고서에서 반영한 구성·표기 원칙 |

## 모델별 실행 근거

- `models/aizynthfinder.md`: 2단계 top route와 검색 통계
- `models/parrot.md`: 주 경로, p-chloro 및 N,N-dimethyl 대안 조건
- `models/askcos_context_recommender.md`: 조건·온도 추천과 누락 시약
- `models/rxn_yields.md`: 표준화 점수, 근사 수율, R² 및 적용 한계
- `models/synthex.md`: 세 번의 실행 결과와 Critic 검토
- `data/results/synthex/`: SynthEx 원본 보고서·manifest·로그
- `data/results/aizynthfinder/fluoxetine.json`: AiZynthFinder 원본 경로 트리
- `data/results/parrot/`, `data/results/askcos_context/`, `data/results/rxn_yields/`: 조건·수율 원본 및 변환 결과

## 작성 우선순위

1. AiZynthFinder의 2단계 환원–O-arylation 경로와 해당 단계의 Parrot·ASKCOS·RXN Yields 결과를 중심 결과로 제시한다.
2. 문헌 p-chloro 경로의 실험 수율과 AI 제안을 비교한다. 서로 다른 출발물질·염 형태·조건을 같은 수율로 취급하지 않는다.
3. N,N-dimethyl 경로는 추가 후보로 간략히 다루고, 반응식에서 demethylation 시약·부산물이 빠진 단계는 수율/조건 결론에서 제외한다.
4. SynthEx의 실패와 DRFP 적용 불가, RXN Yields scaler 근사 문제는 한 개의 짧은 한계 표에 모은다.
5. 성공한 예측·모델 간 일치·문헌과의 연결을 먼저 설명한다. 실행 로그와 상세 재현 명령은 본문을 채우지 말고 GitHub 자료를 인용한다.
6. 경로 점수의 의미, 재고 근거, 수율 적용 가능 여부를 구분하고 단계별 통합 검토안을 제시한다.
7. MOPAC은 별도 추가 분석으로 간단히 요약한다. 기체상 PM7 결과를 반응 장벽, 실험 수율 또는 고체/기체 상태 판정으로 해석하지 않는다.

모든 RXN Yields 퍼센트는 공개 전체 milligram 통계로 환산한 근사 AI 예측이다. 훈련 분할 scaler를 확보하지 못했으며, 이를 실험값이나 문헌값으로 표현하지 않는다.

보고서 작성 모델은 **Solar Mini 4.5 (`solar-mini-4-5`)** 로 표기한다. 이 저장소 환경에서 Solar 호출은 하지 않는다. 최종 보고서는 프로젝트 분석 완료 후 사용자가 지정한 Solar 환경에서 생성한다.
