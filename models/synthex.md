# SynthEx: 경로 모델 실행 기록

## 모델과 실행

- 프로젝트 저장소: [schwallergroup/synthex, submission branch](https://github.com/schwallergroup/synthex/tree/submission)
- 로컬 기준 커밋: `e4ff392ef0e9bdd58799922444901d6e76e5e6fd`
- 방식: 전략 생성, 경로 작성, Critic 검토를 이어가는 LLM 기반 retrosynthesis agent framework
- 로컬 Solar 연동 설정: `synthex/configs/synthex.solar.yml`
- 경로 작성 백엔드: Solar Pro 4 (`solar-pro4`); 보고서 작성용 Solar Mini 4.5와 별개
- 실행 환경: Windows, Python 3.14.7, `synthex/.venv`; SynthEx core 의존성 설치
- AiZynthFinder leaf completion: 비활성화
- 시험 대상: 라세미체 fluoxetine free base, stereochemistry unspecified

SynthEx는 별도 사전학습된 반응 수율 모델이 아니라 LLM agent pipeline이다. AiZynthFinder의 템플릿 검색과 접근법이 달라 후보 경로 생성의 다양성을 위해 추가했다. 다만 원 논문의 복잡 천연물 중심 용도와 달리 fluoxetine은 비교적 단순한 약물이며, 재고/leaf completion을 끈 로컬 프로파일에서는 완결 경로가 특히 제한될 수 있다.

## 결과 요약

| 실행 | 입력/설정 | 결과 |
|---|---|---|
| `fluoxetine_diverse` | 비정규 입력 SMILES, 3 전략, edit 1회 | 파이프라인 상태는 complete. 3개 전략 중 2개가 반응 그래프 작성 오류로 실패. 유일하게 작성된 1단계 ether 절단은 중간체를 누락했고, Critic이 blocking으로 판정. 유효한 경로 없음. |
| `fluoxetine_constrained` | 같은 입력, 완결 역합성 전략만 요청, 3 전략 | 경로 생성 단계에서 6회 제안이 중복 결합/원자 그래프 오류를 고치지 못해 실패. |
| `fluoxetine_canonical` | canonical SMILES, 완결 경로 제약, 2 전략 | 경로 생성 단계에서 6회 제안이 attachment marker 없는 `add_group` 연산을 반복해 실패. |

첫 실행의 `complete`는 파이프라인 단계가 끝났다는 뜻이며, 합성 경로가 검증됐다는 뜻이 아니다. Critic은 유일한 출력 경로가 불완전함을 정확히 걸렀다. 입력 SMILES 표기와 자연어 제약을 바꾼 두 실행도 유효 경로를 만들지 못했다. 따라서 이 물질에서 SynthEx 예측 경로는 **미제공**으로 취급하고, 실패 기록은 모델의 구조 편집 신뢰성 한계 사례로 사용한다.

LLM 사용량:

- 최초 3전략 실행: 36 calls, 총 62,636 tokens
- 제약 재실행: 13 calls, 총 6,945 tokens
- canonical SMILES 재실행: 15 calls, 총 9,032 tokens

원본 보고서·manifest·전략·로그는 `data/results/synthex/`에 보존했다. 호출/토큰 수는 로컬 manifest 기록을 옮겼으며 비용이나 품질 지표로 해석하지 않는다.
