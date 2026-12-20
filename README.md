# AI 신약 유기합성 기말 프로젝트

목표 물질의 분자 구조를 입력받아 AI 모델로 합성 경로, 반응 조건, 단계별 수율을 예측하고, 결과의 근거와 한계를 검토해 재현 가능한 보고서로 정리하는 프로젝트입니다.

> 현재 저장소에는 플루옥세틴 모델 실행 결과와 중간 보고서가 있습니다. 최종 보고서는 분석을 확정한 뒤 마지막에 생성합니다.

## 프로젝트 목표

1. 목표 물질을 정하고 선택 이유와 구조 정보를 기록합니다.
2. 합성 경로, 반응 조건, 수율 예측 모델을 실행하고 결과를 보존합니다.
3. 모델별 결과의 일치점·차이·실패 사례를 비교합니다.
4. 결과를 종합해 실험 우선순위와 추가 검증이 필요한 사항을 제안합니다.
5. 실제 사용한 AI 모델이 이 저장소의 `skill` 지침에 따라 DOCX/PDF 보고서를 작성할 수 있도록 재현 가능한 지침을 제공합니다.

## 목표 물질

- **물질**: 라세미체 플루옥세틴 (racemic fluoxetine)
- **선정 이유**:
  - 항우울제로 사용되는 약물이라 프로젝트의 신약 합성 주제와 관련성이 있습니다.
  - Mannich 반응, 환원, O-아릴화 등 여러 변환을 포함하는 문헌 합성 경로가 있어 경로·조건·수율 모델 결과를 비교하기 적절합니다.
  - 라세미체를 대상으로 하여 비대칭 촉매나 입체선택성 최적화에 범위를 넓히지 않고 경로 예측 자체에 집중할 수 있습니다.
  - 문헌에 보고된 경로가 있어 AI 예측과 비교하고 실패·불일치를 분석할 기준을 마련할 수 있습니다.
- **입력 구조 (SMILES)**: `CNCCC(c1ccccc1)Oc1ccc(cc1)C(F)(F)F`
- **보고 범위**: 라세미체 플루옥세틴을 목표로 합니다. 특정 거울상 이성질체 합성은 범위에서 제외합니다.
- **문헌 근거**: [Classics in Chemical Neuroscience: Fluoxetine](https://pmc.ncbi.nlm.nih.gov/articles/PMC3894728/)

## 모델 후보

| 예측 항목 | 모델 후보 | 저장소 |
|---|---|---|
| 합성 경로 | AiZynthFinder | [MolecularAI/aizynthfinder](https://github.com/MolecularAI/aizynthfinder) |
| 합성 경로 | SyntheX | [schwallergroup/synthex](https://github.com/schwallergroup/synthex/tree/submission) |
| 반응 조건 | ASKCOS Context Recommender | [mlpds_mit/askcosv2/context_recommender](https://gitlab.com/mlpds_mit/askcosv2/context_recommender) |
| 반응 조건 | Parrot | [wangxr0526/Parrot](https://github.com/wangxr0526/Parrot) |
| 수율 | rxn4chemistry/rxn_yields | [rxn4chemistry/rxn_yields](https://github.com/rxn4chemistry/rxn_yields) |
| 수율 | DRFP | [reymond-group/drfp](https://github.com/reymond-group/drfp) |

위 목록은 후보 모델입니다. 실제 사용 모델, 버전, 데이터·가중치, 설치 및 실행 방법은 검토 후 `models/` 문서에 기록합니다. 모델 출력은 실험 결과가 아닌 예측으로 취급합니다.

## 전체 진행 흐름

1. **물질 선정**: 물질명, SMILES, 구조 출처, 선정 근거를 기록합니다.
2. **모델 조사**: 각 모델의 입력 형식, 라이선스, 요구 데이터와 실행 가능성을 확인합니다.
3. **예측 실행**: 경로·조건·수율 결과와 설정, 로그를 보존합니다.
4. **결과 통합**: 단계별 반응, 조건, 수율을 연결하고 모델 간 불일치를 표시합니다.
5. **화학적 검토**: 경로의 타당성, 실험상 고려사항, 불확실성을 검토합니다.
6. **보고서 생성**: 보고서 작성 모델이 `skill/` 지침에 따라 구조 그림을 포함한 DOCX/PDF를 작성합니다. 보고서에는 실제 사용한 모델명과 모델 식별자를 기록합니다 (예: `Solar Mini 4.5 (solar-mini-4-5)`).
7. **재현 및 비교**: 동일 입력과 동일 skill을 사용해 결과를 재현하고, 선택 시 하네스별 차이를 비교합니다.

## 보고서 필수 내용

- 목표 물질과 선정 이유, 구조 이미지
- 사용한 AI 모델, 버전, 입력 및 실행 설정
- 합성 경로와 단계별 중간체 구조
- 단계별 반응 조건과 예측 수율
- 모델 간 결과 비교 및 통합 결론
- 예측 실패, 불일치, 모델 성능과 한계
- 재현 방법과 참고 출처

보고서는 최대 20쪽의 DOCX 또는 PDF로 작성합니다. 문장은 함축적으로 쓰고 핵심 결과와 판단만 남기며, 반복 설명은 줄입니다. 조건이나 수율을 얻지 못한 경우 임의로 채우지 않고 실패 또는 미제공으로 명시합니다.

## 저장소 구성

```text
.
├── README.md                 # 프로젝트 개요와 진행 안내
├── skill/SKILL.md            # 보고서 Skill 전체 — 내용 규칙과 실행 절차
├── models/                   # 모델별 정보, 설치·실행 안내와 출처
├── src/                      # 타깃 준비, 경로 실행/변환, 구조 그림, 조건·수율 추론 코드
│   └── report/               # 보고서 사전 점검·렌더링·DOCX 변환 스크립트
├── data/                     # 입력과 모델별 원본 결과; 새 타깃별 작업은 data/targets/<slug>/
│   └── targets/<slug>/report/  # 보고서 원고, 실행 기록, 이전 보고서 백업
├── report/                   # 최종 보고서
├── .opencode/
│   └── skills/
│       └── synthesis-report-update/  # OpenCode 진입점 — skill/SKILL.md를 가리키는 포인터
```

## 분석 선택 근거

각 단계에서 왜 해당 모델·데이터·비교 방법을 선택했는지, 왜 필요한지, 해석에 어떤 한계가 있는지 보고서에 간결하게 설명합니다. 현재 수율 보정 절차와 배점 항목의 연결 근거는 `skill/SKILL.md`에 정리되어 있습니다.

## 새 물질 입력과 재현

`skill/SKILL.md`는 보고서 작성 규칙이며, 물질 예측에는 각 모델 코드·가중치·설정·stock 데이터가 추가로 필요합니다. 큰 모델 자산은 용량이나 라이선스 때문에 GitHub에 포함하지 않습니다. 새 타깃 입력, 실행 순서, 출력 폴더와 모델을 구동할 수 없을 때의 처리 규칙은 `skill/SKILL.md`에 있습니다. 보고서 스크립트는 `src/report/` 아래에 있습니다. 실행 helper는 `src/prepare_target.py`, `src/run_aizynthfinder.py`, `src/extract_aizynth_route.py`, `src/render_route.py`, `src/run_askcos_conditions.py`, `src/predict_yield.py`입니다.

각 타깃의 결과는 `data/targets/<target-slug>/`에서 분리합니다. 플루옥세틴 결과를 다른 물질에 재사용하지 않으며, 필요한 모델 자산이나 서비스가 없을 때는 예측을 꾸며내지 않고 미실행 사유를 기록합니다. 보고서 작성 모델은 **Solar Mini 4.5 (`solar-mini-4-5`)**이고, 최종 보고서는 분석 완료 후 생성합니다.

## 사용한 하네스

작업 단계마다 쓴 하네스가 다릅니다.

| 단계 | 하네스 | 비고 |
|---|---|---|
| 모델 설치·파이프라인 실행 (경로·조건·수율, MOPAC, EPI Suite, 3D/SASA) | Codex CLI | 스킬은 이 저장소의 GitHub 링크를 주어 읽혔습니다 |
| 보고서 생성·갱신 | OpenCode + Solar Mini 4.5 | 아래 절차 |
| 하네스 비교 실험 | OpenCode 2.5.1 · Pi 1.10.0 · Feynman 0.5.85 | 같은 스킬·같은 입력, `data/targets/<slug>/harness_comparison/` |

스킬을 읽히는 방법은 두 가지입니다. 저장소를 clone해 `skill/SKILL.md`를 쓰거나, 하네스에 이 저장소의 GitHub 링크를 주어 그 파일을 읽게 하는 방법입니다. 둘 다 실제로 사용했습니다. 다만 스크립트 실행과 모델 자산은 clone한 작업 폴더가 필요합니다.

## OpenCode 갱신

OpenCode에서 Solar Mini 4.5를 선택하고 `@synthesis-report-update 플루옥세틴 보고서를 최신 원본으로 갱신해줘`라고 호출하면 최신 원본을 점검하고, Solar Mini 4.5가 원고를 갱신·작성한 뒤 `report/report.docx`를 백업/렌더링/검증/교체합니다. 검증이 끝나면 보고서와 해당 원고·매니페스트만 현재 브랜치에 커밋·푸시합니다.

스킬 내용은 모두 **`skill/SKILL.md` 한 파일**에 있습니다 — 보고서 내용 규칙과 실행 절차가 같이 들어 있으며, `skill/`에는 이 파일 하나만 둡니다. 스크립트는 `src/report/`에, 원고·실행 기록·백업은 `data/targets/<target-slug>/report/`에 둡니다. 규칙을 고칠 때는 `skill/SKILL.md`만 고칩니다.

`.opencode/skills/synthesis-report-update/SKILL.md`은 OpenCode가 스킬을 찾을 수 있게 두는 14줄짜리 포인터입니다. OpenCode는 `.opencode/skills/`, `.claude/skills/`, `.agents/skills/`에서만 스킬을 찾고 저장소 루트의 `skill/`은 찾지 않아서 필요합니다.

`report/`에는 최신 보고서 1개만 둘니다. 렌더러가 렌더링 성공 후 그 외의 파일을 삭제해 이 규칙을 강제합니다.

## 추가 분석 항목

기본 예측 파이프라인을 정리한 뒤 선택적으로 진행합니다.

- OpenCode, pi, Feynman 등 하네스에서 동일한 skill을 사용한 결과 비교
- MOPAC 계산 결과를 활용한 보조 분석
- EPI Suite의 BP/MP 등 물성 추정치를 활용한 상태·취급 분석
- Discovery Studio Visualizer를 이용한 3차원 구조 및 반응물 접근성 검토

추가 분석은 계산 조건과 한계를 함께 기록하고, 예측만으로 실험적 결론을 단정하지 않습니다.

## 재현성 원칙

- 물질 입력(SMILES 포함), 모델 버전, 설정, 실행 날짜를 기록합니다.
- 모델 결과 원본과 변환·통합 결과를 구분해 보존합니다.
- 실패한 실행도 오류 원인과 함께 기록합니다.
- 보고서 문체나 구성이 개선되어야 하면 보고서 문장을 직접 고치는 대신 `skill/` 프롬프트를 개선하고 다시 생성합니다.
- 외부 모델의 가중치와 데이터는 라이선스 및 용량을 확인하고, 저장소에 포함할 수 없는 경우 공식 다운로드 절차를 안내합니다.

## 진행 현황

- [x] 프로젝트 목표 및 후보 모델 정리
- [x] 목표 물질 선정: 라세미체 플루옥세틴 (선정 이유 및 범위 기록)
- [x] 주요 모델 실행 및 한계 기록 (AiZynthFinder, Parrot, ASKCOS Context, RXN Yields; SynthEx 3회 실행 실패/경로 검증 사례 기록; DRFP 체크포인트 도메인 불일치)
- [x] 대체 물질 사전 점검 (aspirin, acetaminophen은 단일 단계로 너무 단순하고, ibuprofen은 현재 AiZynthFinder 설정에서 해결 경로 없음; fluoxetine 유지 근거 기록)
- [x] RXN Yields 표준화 출력의 근사 환산 (공개 전체 milligram 통계 사용; 훈련 분할 통계와 다른 점을 한계로 기록)
- [x] MOPAC PM7 보조 분석 (7개 구조, 정상 수렴; 해석 한계 기록)
- [x] 예측 파이프라인 통합 (fluoxetine 주/대체 경로 조건·수율 비교 완료; DRFP 적합 모델 필요)
- [x] 실제 사용 모델명을 기록하는 skill 작성 및 반복 개선
- [x] 보고서 생성 및 재현 검토 (2026-12-21 최종 보고서 생성, OpenCode 갱신 스킬 연결)
- [x] MOPAC PM7 구조 비교 분석 (7개 구조; 계산 조건·출력·한계 기록: `skill/SKILL.md`의 추가 분석 규칙 및 `data/results/mopac/summary.json`)
- [x] 새 타깃의 Skill 실행 절차·입출력 규격·경로·조건·수율 helper 실행 검증 (aspirin 1단계 예시로 확인; 다단계 경로는 미검증, 기록은 `data/targets/aspirin-helper-validation/`)
- [x] 선택적 추가 분석 (EPI Suite 물성, Discovery Studio 3D/SASA, 하네스 비교 결과 반영)

