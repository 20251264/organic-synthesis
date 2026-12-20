# 보고서 산출물

Solar Mini 4.5(`solar-mini-4-5`)로 생성한 DOCX를 이 폴더에 저장합니다. 산출물에는 실제 작성 모델명과 모델 식별자를 표시합니다. 확인되지 않은 provider/variant 설정은 기재하지 않습니다. 모델 실행 원본과 실행 설정은 별도 파일로 보존하고 보고서의 예측값/계산값/문헌값을 구분합니다.

현재 산출물은 **2026-12-17 중간 보고서**입니다. AiZynthFinder 주 경로, 조건·수율 예측과 적용 판정, p-Cl 문헌 대안, N,N-dimethyl 후보, SynthEx 결과, MOPAC PM7 보조 분석을 반영했습니다. 구조 그림 2개와 5개 표(모델/실행, 통합 경로/조건/수율, 모델/문헌 비교+단계별 검토안, 실패/한계/확인 사항 6행, MOPAC)로 결과를 정리했습니다. 최종 후보 선정, ADMET/물성 필터, 실험 검증은 아직 수행하지 않았습니다.

- `AI_예측_기반_라세미체_플루옥세틴_합성경로_분석_중간보고서_2026-12-17.docx` (현재 중간 보고서)
- `AI_예측_기반_라세미체_플루옥세틴_합성경로_분석_중간보고서_2026-12-16.docx` (이전 중간 보고서/형식 참고)
- `figures/fig1_target.png`, `figures/fig2_route.png` (보고서 그림)
- `make_report_2026-12-17.py` (12-17 보고서 재생성), `make_report.py` (12-16 보고서 재생성)
- `source_manifest.md` (Solar Mini가 새 보고서에서 읽을 최신 자료와 역할)

추가 보고서 갱신은 Solar Mini 4.5에서 보고서 작성 Skill을 호출해 수행합니다. 모델 식별자는 `solar-mini-4-5`입니다. 본문은 경로/조건/수율 적용 판정, 모델/문헌 비교와 단계별 통합 검토안, 최대 6행의 실패·한계 표, MOPAC 보조 분석을 포함해 5–7쪽을 목표로 하며 최대 20쪽을 넘기지 않습니다.

작성 지침은 [`../skill/SKILL.md`](../skill/SKILL.md), 실행 흐름은 [`../skill/WORKFLOW.md`](../skill/WORKFLOW.md), 기본 구조는 [`report_template.md`](report_template.md), 읽을 자료 목록은 [`source_manifest.md`](source_manifest.md)를 참고하세요. 교수님 예시 보고서 검토 내용은 [`../docs/example_report_review.md`](../docs/example_report_review.md)에 기록했습니다. 최종 후보/추가 분석 검토 후 진행 보고서와 구분해 최종 보고서를 작성합니다.