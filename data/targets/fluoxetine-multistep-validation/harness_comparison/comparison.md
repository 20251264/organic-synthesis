# Solar Mini 4.5 하네스 비교

## 실행 조건

- 공통 모델 ID: `upstage/solar-mini-4-5` (Solar Mini 4.5)
- 공통 컨텍스트: 저장소 `skill/SKILL.md` 원문과 `harness_benchmark_input.md`를 결합한 `common_prompt.md` (29,006 bytes; SHA-256 `E392F93CEDCFC5317B50EB65B90EC02234EBB15D8AC18A7FA7FC12F5BC97BD13`)
- 공통 요청: 동일한 다섯 절 한국어 해석. 외부 검색·파일 편집·실험값 추가를 금지.
- OpenCode 2.5.1: `--standalone`; 임시 benchmark agent에서 도구 차단. 1회차는 `steps=1`로 제한해 완성 문장을 반환하지 못했고, 제한을 제거해 2회차 결과를 채택.
- Pi 1.10.0: `--no-tools --no-session --thinking off`.
- Feynman 0.5.85: `--no-session --thinking off`; 같은 컨텍스트를 임시 작업 폴더 파일로 주고 읽도록 요청. Feynman CLI는 `--no-tools` 옵션을 지원하지 않아 기본 도구 설정이 남았지만, 외부 검색·파일 편집 금지 지시를 주었고 작업 폴더도 임시 폴더로 격리했다.

하네스별 기본 system prompt와 도구 설정은 다르다. 따라서 이는 동일 모델·동일 자료의 **정성 비교**이며, 통제된 성능 벤치마크나 통계적 우열 검정은 아니다. API temperature도 각 하네스 기본값을 사용했다.

## 간단 평가

각 항목은 0점(누락/오류), 1점(부분 충족), 2점(충족)이다.

| 항목 | OpenCode | Pi | Feynman |
|---|---:|---:|---:|
| 완결 경로와 조건 후보를 정확히 요약 | 2 | 2 | 2 |
| 표준화 수율을 퍼센트와 구분 | 2 | 2 | 2 |
| EPI Suite 물성·모델 차이·추정 한계 | 2 | 2 | 2 |
| 3D SASA 근거와 Discovery Studio 범위 구분 | 2 | 2 | 2 |
| 성공·부적용·실패 구분 및 통합 결론 | 2 | 2 | 2 |
| **합계** | **10/10** | **10/10** | **10/10** |

세 출력은 핵심 과학 사실에서 일치했다. 모두 AiZynthFinder 경로는 성공했지만 `Unrecognized` 분류는 별도 한계라고 설명했고, Parrot의 NaBH₄/MeOH와 두 조건 모델의 NaH/DMSO 일치를 반영했다. 모두 수율 점수를 퍼센트로 취급하지 않았고, EPI Suite 추정값과 용해도 모델 간 차이를 보존했으며, SASA를 Discovery Studio 반응 계산으로 주장하지 않았다.

차이는 표현 방식에 집중됐다. Pi는 표를 사용해 조건 후보를 빠르게 비교했고, OpenCode는 ASKCOS 후보가 불완전할 수 있다는 이유를 설명한 뒤 결론까지 길게 연결했다. Feynman은 실행 성공·부적용 출력·경로 생성 실패를 항목별로 가장 명시적으로 나눴다. 실제 결과물에서는 Pi의 표 구성을 참고하고 Feynman의 상태 구분을 적용하되, 세 초안의 사실상 결론은 동일해 모델 성능 우열을 주장할 근거는 없다.

## 원본 출력

- `opencode.md`
- `pi.md`
- `feynman.md`
- API 이벤트 및 CLI 원본: `opencode_raw.jsonl`, `pi_raw.txt`, `feynman_raw.txt`
