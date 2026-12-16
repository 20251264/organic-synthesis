# -*- coding: utf-8 -*-
"""Build the interim fluoxetine synthesis report as DOCX.

The numbers come from the repository records listed in the report. The report
is an interim/progress document: no experimental validation, ADMET filter, or
final candidate selection has been performed.
"""
from pathlib import Path
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

ROOT = Path(__file__).resolve().parent
FIG = ROOT / "figures"
OUT = ROOT / "AI_예측_기반_라세미체_플루옥세틴_합성경로_분석_중간보고서_2026-12-16.docx"


def set_run_font(run, size=11, bold=False, italic=False, color=None):
    run.font.name = "Malgun Gothic"
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    if color is not None:
        run.font.color.rgb = RGBColor.from_string(color)
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    rfonts.set(qn("w:eastAsia"), "Malgun Gothic")


def body(text="", size=11, bold=False, italic=False, color=None, space_after=4,
         align=None, line=1.15):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = line
    if align is not None:
        p.alignment = align
    if text:
        r = p.add_run(text)
        set_run_font(r, size=size, bold=bold, italic=italic, color=color)
    return p


def bullet(text, size=11, space_after=2):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.12
    r = p.add_run(text)
    set_run_font(r, size=size)
    return p


def h1(text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(14)
    p.paragraph_format.space_after = Pt(6)
    r = p.add_run(text)
    set_run_font(r, size=16, bold=True, color="1F4E79")
    return p


def h2(text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(4)
    r = p.add_run(text)
    set_run_font(r, size=13, bold=True, color="2E75B6")
    return p


def caption(text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(8)
    r = p.add_run(text)
    set_run_font(r, size=9, italic=True, color="444444")
    return p


def shade(cell, hex_color):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_color)
    tc_pr.append(shd)


def set_cell_margins(cell, top=60, start=90, bottom=60, end=90):
    tc_pr = cell._tc.get_or_add_tcPr()
    mar = OxmlElement("w:tcMar")
    for tag, value in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        node = OxmlElement(f"w:{tag}")
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")
        mar.append(node)
    tc_pr.append(mar)


def add_table(headers, rows, widths_cm, font_size=8.5, header_size=8.5):
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False

    hdr = table.rows[0].cells
    for i, text in enumerate(headers):
        hdr[i].text = ""
        p = hdr[i].paragraphs[0]
        p.paragraph_format.space_after = Pt(0)
        r = p.add_run(text)
        set_run_font(r, size=header_size, bold=True, color="FFFFFF")
        shade(hdr[i], "1F4E79")
        set_cell_margins(hdr[i])

    for row_values in rows:
        cells = table.add_row().cells
        for i, text in enumerate(row_values):
            cells[i].text = ""
            p = cells[i].paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.05
            r = p.add_run(str(text))
            set_run_font(r, size=font_size)
            set_cell_margins(cells[i])

    for row in table.rows:
        for i, cell in enumerate(row.cells):
            cell.width = Cm(widths_cm[i])
    return table


def figure(path, width_cm, cap):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(2)
    p.add_run().add_picture(str(path), width=Cm(width_cm))
    caption(cap)


# ---------------------------------------------------------------------------
# Document setup
# ---------------------------------------------------------------------------
doc = Document()

section = doc.sections[0]
section.page_width = Cm(21.0)
section.page_height = Cm(29.7)
section.top_margin = Cm(2.0)
section.bottom_margin = Cm(2.0)
section.left_margin = Cm(2.2)
section.right_margin = Cm(2.2)

normal = doc.styles["Normal"]
normal.font.name = "Malgun Gothic"
normal.font.size = Pt(11)
normal.element.rPr.rFonts.set(qn("w:eastAsia"), "Malgun Gothic")
normal.paragraph_format.line_spacing = 1.15
normal.paragraph_format.space_after = Pt(4)

# Footer
footer = section.footer
fp = footer.paragraphs[0]
fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
fr = fp.add_run("AI 예측 기반 라세미체 플루옥세틴 합성 경로 분석 — 중간 보고서 (2026-12-16)")
set_run_font(fr, size=8, color="666666")

# ---------------------------------------------------------------------------
# Title and execution conditions
# ---------------------------------------------------------------------------
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(12)
p.paragraph_format.space_after = Pt(2)
r = p.add_run("AI 예측 기반 라세미체 플루옥세틴 합성 경로 분석")
set_run_font(r, size=20, bold=True, color="1F4E79")

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_after = Pt(2)
r = p.add_run("중간 보고서 — 2026-12-16 기준 실제 수행 및 진행 중 범위")
set_run_font(r, size=13, bold=True)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_after = Pt(10)
r = p.add_run("작성 모델: Solar Mini 4.5 (provider: upstage, model ID: solar-mini-4-5, variant: max / reasoningEffort: max)")
set_run_font(r, size=10.5, color="333333")

body("이 보고서는 최종 보고서가 아니라, 2026-12-16까지 실제로 완료되었거나 진행 중인 합성 예측 작업을 정리한 중간 보고서입니다. "
     "최종 후보 선정, ADMET/물성 최종 필터, 실험적 검증은 아직 수행되지 않았습니다. "
     "경로·조건·수율 값은 AI 예측이며, 문헌값은 특정 조건의 실험 보고값입니다. 예측값을 실험 결과처럼 서술하지 않습니다.",
     space_after=8)

h2("보고서 작성 실행 조건")
add_table(
    ["항목", "기록"],
    [
        ["작성 모델", "Solar Mini 4.5 (upstage/solar-mini-4-5), variant max, reasoningEffort max"],
        ["모델 기본/선택", "`/api/model/default`는 solar-pro4를 반환했으나, 작성은 현재 세션 및 `/report` 커맨드 설정(solar-mini-4-5#max)으로 수행"],
        ["Context / output limit", "524,288 / 131,072 토큰"],
        ["작성 전 컨텍스트 창", "measured 64,250 / 524,288 (약 12.3%); compaction trigger 445,645; reserve 78,643"],
        ["컴팩션 상태", "compacted true, compactionCount 1 (창은 컴팩션 후 측정값)"],
        ["세션 누적 토큰", "input 3,904,562 / output 38,882 / reasoning 98,247 / cache read 24,238,336 (조회 시점)"],
        ["선택 방법", "현재 세션 모델(max) 및 `/report` 커맨드의 `model: upstage/solar-mini-4-5#max`; `--thinking`은 reasoning level을 바꾸는 옵션이 아님"],
        ["주의", "`max`는 설정이며 더 많은 reasoning 토큰이나 더 나은 답을 보장하지 않음. 실제 사용한 모델만 사용 모델로 기재"],
    ],
    widths_cm=[4.2, 12.6],
    font_size=8.5,
)
caption("표 1. 보고서 작성 실행 조건 (2026-12-16 조회값).")

# ---------------------------------------------------------------------------
# 0. Summary
# ---------------------------------------------------------------------------
h1("0. 요약")
body("라세미체 플루옥세틴(SMILES `CNCCC(Oc1ccc(C(F)(F)F)cc1)c1ccccc1`, 입체화학 미지정, free base)을 목표로 "
     "AiZynthFinder 4.4.1로 2단계 경로를 생성하고, Parrot·ASKCOS Context Recommender로 단계별 조건을, "
     "rxn4chemistry/rxn_yields로 표준화된 수율 출력을 예측했습니다. "
     "경로는 N-methyl-3-amino-1-phenylpropan-1-one의 케톤 환원과 p-fluorobenzotrifluoride의 SNAr 아릴 에터화입니다.")
body("Parrot은 1단계에 NaBH₄/메탄올, 2단계에 NaH/DMSO를 상위 조건으로 제안했고, ASKCOS는 2단계 상위 1위로 "
     "NaH/DMSO(64.83 °C), 대안으로 KOH/DMSO(94.94 °C)를 제안했습니다. "
     "RXN Yields의 표준화 출력은 0.4875와 -0.7264이며, 공개된 전체 milligram 통계로 근사 역변환하면 각각 69.83%, 37.49%입니다. "
     "p-chloro(4-chlorobenzotrifluoride) 대안에서는 -0.8438 → 34.36%가 나왔습니다.")
body("문헌은 p-chloro/KOH/DMSO 100 °C 10 h에서 fluoxetine hydrochloride 87%, "
     "p-chloro/t-BuOK/NMP 80 °C 6 h에서 free base 90%를 보고합니다. "
     "반면 p-fluoro/NaH/DMSO 기존 경로는 hydrochloride 63%로 보고되며 취급 위험도 지적됩니다. "
     "따라서 경로 타당성과 조건 일부는 문헌과 겹치지만, 수율은 근사 AI 예측과 다른 조건의 문헌값이 직접 일치하지 않습니다.")
body("DRFP는 Buchwald–Hartwig용 체크포인트라 플루옥세틴에 적용하지 않았고, SynthEx/Solar Pro 4는 3회 실행 모두 유효 경로를 제공하지 못했습니다. "
     "AiZynthFinder의 N,N-dimethyl 3단계 대안은 마지막 N-demethylation 입력이 불완전합니다. "
     "정확한 RXN Yields 훈련 분할 scaler는 확보하지 못했습니다. "
     "실험적 검증, ADMET 최종 필터, 최종 후보 선정은 미수행입니다. "
     "우선 검토 경로는 p-chloro/KOH/DMSO 또는 p-chloro/t-BuOK/NMP 문헌 조건이며, "
     "1단계 환원제와 조건 완성도, 안전성, 실제 수율·순도 확인이 다음 단계입니다.", space_after=8)

# ---------------------------------------------------------------------------
# 1. Target
# ---------------------------------------------------------------------------
h1("1. 목표 물질과 선정 이유")
add_table(
    ["항목", "내용"],
    [
        ["물질", "라세미체 플루옥세틴 (racemic fluoxetine)"],
        ["SMILES", "`CNCCC(Oc1ccc(C(F)(F)F)cc1)c1ccccc1`"],
        ["형태/입체화학", "free base; 입체화학 미지정(라세미체 목표). 특정 거울상 이성질체 합성은 범위에서 제외"],
        ["출처", "PubChem CID 3386 (https://pubchem.ncbi.nlm.nih.gov/compound/3386)"],
        ["핵심 결합", "아미노 케톤의 카보닐 환원(1단계)과 아릴 플루오라이드의 SNAr 아릴 에터화(2단계)"],
        ["문헌 근거", "WO1994000416A1; US5166437A; Perrine et al., J. Chem. Educ. 1998 (아래 4절)"],
    ],
    widths_cm=[4.2, 12.6],
    font_size=9,
)
caption("표 2. 목표 물질과 입력 범위.")

figure(FIG / "fig1_target.png", 12.5,
       "그림 1. 라세미체 플루옥세틴 구조(입체화학 미지정, free base).")

body("선정 이유는 다음과 같습니다.", space_after=2)
bullet("항우울제로 사용되는 약물이라 AI 신약 유기합성 프로젝트의 주제 관련성이 있습니다.")
bullet("아미노 케톤, 환원, SNAr 아릴화 등 여러 변환을 포함하는 문헌 경로가 있어 경로·조건·수율 모델 결과를 비교하기 적절합니다.")
bullet("라세미체를 대상으로 하여 비대칭 촉매나 입체선택성 최적화에 범위를 넓히지 않고 경로 예측 자체에 집중할 수 있습니다.")
bullet("특허와 교육용 보고에 실험 경로가 있어 AI 예측과 비교하고 실패·불일치를 분석할 기준을 확보할 수 있습니다.")
bullet("SMILES에 입체화학이 없으므로 거울상 조성이나 제조 재현성은 이 보고서의 결론이 아닙니다.", space_after=6)

body("범위: 주 2단계 경로와 N,N-dimethyl 3단계 대안(마지막 N-demethylation 단계 불완전 포함)의 예측·비교·한계 검토까지입니다. "
     "스케일업, 비용, 독성, ADMET, 실제 합성·분석은 포함하지 않습니다. "
     "문헌값의 염 형태(hydrochloride vs free base)와 출발물질·조건이 다르므로, "
     "수율을 하나의 경로 전체 값으로 합산하지 않습니다.", space_after=6)

# ---------------------------------------------------------------------------
# 2. Models
# ---------------------------------------------------------------------------
h1("2. 사용한 모델과 실행 정보")
body("경로 생성은 후보 반응 경로를 만들고, 조건 예측은 각 변환에 필요한 반응 환경(촉매·용매·염기·온도)을 연결하며, "
     "수율 예측은 단계별 점수를 단위가 있는 참고값으로 해석하기 위해 사용했습니다. "
     "SynthEx는 LLM agent 기반 경로 생성 모델로 검토했지만, 3회 실행 모두 유효한 플루옥세틴 경로를 제공하지 못했습니다. "
     "DRFP는 교차 표현 방식 비교를 위해 검토했지만, 저장된 체크포인트가 Buchwald–Hartwig 반응용이어서 플루옥세틴에는 적용하지 않았습니다. "
     "모델 출력은 예측이며 실험 조건이 아닙니다.", space_after=6)

add_table(
    ["예측 항목", "모델·버전·식별자", "입력/설정", "실행 환경", "결과 파일/상태"],
    [
        ["합성 경로", "AiZynthFinder 4.4.1, commit 21ff546d5f22331b078390a2f12dc04defc3f39c",
         "expansion/filter: uspto; ZINC stock 17,422,831; 100 iterations, 최대 6 transforms, 120초 제한",
         "Conda `aizynth-course`; CPU/GPU 자산 사용",
         "`data/results/aizynthfinder/fluoxetine.json`; 2단계 해결"],
        ["반응 조건", "Parrot, commit 0fb2325567e21011589641544e32427c8244e2a9",
         "`config_inference_use_uspto.yaml`; checkpoint `Parrot_train_in_USPTO_Condition_enhance`; top-15; `use_temperature: false`",
         "Conda `parrot_py39`, Python 3.9, PyTorch 1.13.1, Transformers 4.18.0, NumPy 1.26.4, CPU",
         "`data/results/parrot/fluoxetine_conditions.csv`, `fluoxetine_p_chloro_conditions.csv`"],
        ["반응 조건", "ASKCOS Context Recommender v2 FP, commit d3422bf7681d6dd62abec214ac2ddbb319d6031f",
         "CPU 서비스 `127.0.0.1:9901`; `n_conditions: 5`; 온도 단위 K",
         "Conda `context_recommender_py38`, CPU",
         "`data/results/askcos_context/step1.json`, `step2.json`, `fluoxetine_p_chloro.json`"],
        ["수율", "rxn4chemistry/rxn_yields, commit d9e6b87ce1b881978490d68bfc00021e3b48127a",
         "checkpoint `uspto_milligram_random_test_epochs_2_pretrained/checkpoint-30204-epoch-2`; `max_seq_length: 300`; CPU",
         "Conda `yields_py38`, CPU",
         "`data/results/rxn_yields/fluoxetine_yields.json`, `..._approx.json`; 표준화 출력 + 근사 %"],
        ["수율(참고)", "DRFP + 저장된 XGBoost 체크포인트",
         "`drfp/notebooks/buchwald_hartwig_model.pkl`; Buchwald–Hartwig 도메인",
         "XGBoost 3.2.0 직렬화 호환 오류",
         "미실행/미제공; 플루옥세틴 수율 모델로 사용하지 않음"],
        ["합성 경로(LLM agent)", "SynthEx + Solar Pro 4(경로 백엔드), SynthEx commit e4ff392ef0e9bdd58799922444901d6e76e5e6fd",
         "`configs/synthex.solar.yml`; 3 runs(diverse/constrained/canonical); AiZynthFinder leaf completion off",
         "Windows, Python 3.14.7, `synthex/.venv`",
         "`data/results/synthex/*`; 유효 경로 없음(실패/미제공)"],
        ["보고서 작성", "Solar Mini 4.5 (upstage/solar-mini-4-5), variant max",
         "`reasoningEffort: max`; context/output 524,288/131,072",
         "현재 세션 및 `/report` 커맨드 설정",
         "이 DOCX; 컴팩션 후 측정 창 64,250/524,288, compacted true/count 1"],
    ],
    widths_cm=[2.4, 3.6, 4.2, 3.4, 4.0],
    font_size=7.8,
    header_size=8.2,
)
caption("표 3. 사용한 모델과 실행 정보.")


body("AiZynthFinder는 2026-12-16 18:49:24에 실행을 시작해 26.58초 만에 해결했고, "
     "첫 해결은 iteration 3(4.54초)이었습니다. 방문 노드 505개, 총 route 109개 중 solved route 37개, "
     "최고 state score 0.9940398539입니다. "
     "이 점수는 검색·정책 점수이며 실험 성공 확률이 아닙니다. "
     "ZINC stock 판정은 내부 파일 기준이고 실제 공급·가격을 확인한 값이 아닙니다.", space_after=4)

body("Parrot의 `scores`는 조건 순위 점수이고 확률·수율이 아닙니다. "
     "ASKCOS의 점수 역시 ranking score이며 온도만 별도로 반환됩니다. "
     "RXN Yields의 출력은 표준화된 회귀 값이므로 백분율로 그대로 읽으면 안 되고, "
     "아래 근사 역변환은 공개 전체 통계 기반 근사치입니다.", space_after=4)

body("SynthEx는 Solar Pro 4를 경로 작성 백엔드로 쓰는 LLM agent 파이프라인입니다. "
     "`fluoxetine_diverse`는 3전략 중 2개가 route builder 오류(중복 add_bond, 단계 2의 map id 부재)로 실패하고, "
     "1개 1단계 ether 절단 경로는 벤질아민 중간체를 누락해 Critic이 blocking 판정했습니다. "
     "`fluoxetine_constrained`와 `fluoxetine_canonical`은 경로 생성 단계에서 각각 중복 결합과 "
     "attachment marker 없는 add_group 오류로 실패했습니다. "
     "LLM 사용량은 36 calls/62,636 tokens, 13/6,945, 15/9,032입니다. "
     "따라서 SynthEx는 유효한 플루옥세틴 경로를 추가 제공하지 못했고, 결과는 실패/미제공으로 기록합니다. "
     "경로 백엔드는 Solar Pro 4이며, 이 보고서 작성은 별도의 Solar Mini 4.5(max)로 수행했습니다.", space_after=4)

p = doc.add_paragraph()
p.paragraph_format.space_after = Pt(2)
r = p.add_run("재현 명령(요약)")
set_run_font(r, size=11, bold=True)
body("AiZynthFinder: `conda run -n aizynth-course aizynthcli --smiles \"CNCCC(c1ccccc1)Oc1ccc(cc1)C(F)(F)F\" "
     "--config \"<AIZYNTH_ASSETS>/config.yml\" --output data/results/aizynthfinder/fluoxetine.json --log_to_file`", size=9, space_after=2)
body("ASKCOS: `src/run_askcos_conditions.py` (CPU 서비스 `127.0.0.1:9901`, 각 반응 상위 5개 조건)", size=9, space_after=2)
body("수율: `src/predict_yield.py --checkpoint .../checkpoint-30204-epoch-2 --input data/inputs/fluoxetine_reactions.txt "
     "--output data/results/rxn_yields/fluoxetine_yields.json`; 근사 환산은 `fluoxetine_yields_approx.json`의 통계 사용", size=9, space_after=2)
body("DRFP: 해당 없음(플루옥세틴 도메인 체크포인트 아님, 직렬화 오류).", size=9, space_after=6)

# ---------------------------------------------------------------------------
# 3. Route
# ---------------------------------------------------------------------------
h1("3. 예측 합성 경로")
figure(FIG / "fig2_route.png", 17.0,
       "그림 2. 2단계 경로와 p-클로로벤조트리플루오라이드(4-chlorobenzotrifluoride) 대안. "
       "1단계는 케톤 환원, 2단계는 아릴 에터화(SNAr)이며, 2′는 아릴 할라이드만 바꾼 대안입니다.")

add_table(
    ["단계", "반응물 → 생성물", "반응 유형", "예측 조건", "예측 수율(근사 AI)", "출처/모델"],
    [
        ["1",
         "`CNCCC(=O)c1ccccc1` → `CNCCC(O)c1ccccc1`\n(N-methyl-3-amino-1-phenylpropan-1-one → N-methyl-3-amino-1-phenylpropan-1-ol)",
         "케톤 환원",
         "Parrot: NaBH₄/메탄올(top-1). ASKCOS: 메탄올만(59.68 °C, 환원제 없음) 또는 THF/LiAlH₄(17.05 °C, top-4)",
         "표준화 0.4875 → 약 69.83%",
         "Parrot CSV; ASKCOS `step1.json`; RXN Yields `fluoxetine_yields.json`"],
        ["2",
         "`CNCCC(O)c1ccccc1` + `Fc1ccc(C(F)(F)F)cc1` → `CNCCC(Oc1ccc(C(F)(F)F)cc1)c1ccccc1`\n(아미노 알코올 + p-fluorobenzotrifluoride → 라세미체 플루옥세틴)",
         "SNAr/아릴 에터화",
         "Parrot: NaH/DMSO(top-1). ASKCOS: NaH/DMSO(64.83 °C) 또는 KOH/DMSO(94.94 °C)",
         "표준화 -0.7264 → 약 37.49%",
         "Parrot CSV; ASKCOS `step2.json`; RXN Yields `fluoxetine_yields.json`"],
        ["2′",
         "`CNCCC(O)c1ccccc1` + `Clc1ccc(C(F)(F)F)cc1` → `CNCCC(Oc1ccc(C(F)(F)F)cc1)c1ccccc1`\n(아미노 알코올 + 4-chlorobenzotrifluoride → 동일 플루옥세틴)",
         "SNAr/아릴 에터화(할라이드 치환)",
         "Parrot: NaH/DMF(top-1), NaH/DMSO(top-2), t-BuOK/DMSO(top-3). ASKCOS: NaH/DMSO(67.53 °C), t-BuOK/DMSO(79.11 °C)",
         "표준화 -0.8438 → 약 34.36%",
         "Parrot `fluoxetine_p_chloro_conditions.csv`; ASKCOS `fluoxetine_p_chloro.json`; RXN Yields `fluoxetine_p_chloro_yield_approx.json`"],
    ],
    widths_cm=[1.3, 4.1, 2.4, 4.4, 3.0, 5.0],
    font_size=7.8,
    header_size=8.2,
)
caption("표 4. 예측 경로와 단계별 조건·수율. 수율은 공개 전체 milligram 통계 기반 근사 역변환이며, "
        "실험 수율이나 문헌 수율이 아님.")

body("1단계 생성물인 아미노 알코올은 2단계 출발물질입니다. "
     "2단계에서는 아미노 알코올의 하이드록실이 NaH로 탈양성자화된 뒤 p-fluorobenzotrifluoride의 아릴 C–F 결합을 SNAr로 치환합니다. "
     "p-클로로 대안은 아릴 할라이드만 바꾼 같은 변환이며, 생성물은 동일한 라세미체 플루옥세틴(free base)입니다. "
     "경로의 두 단계는 문헌의 핵심 결합 형성(환원 및 아릴 에터화)과 일치합니다.", space_after=4)

body("근사 단계 수율의 단순 곱은 p-fluoro 경로에서 69.83% × 37.49% ≈ 26.2%, "
     "p-chloro 경로에서 69.83% × 34.36% ≈ 24.0%입니다. "
     "이는 두 단계가 독립이고 근사 보정값이 동일한 척도라는 가정에서만 성립하는 참고값이며, "
     "경로 전체 수율의 실험적 추정치로 사용하지 않습니다.", space_after=4)

add_table(
    ["모델/대안", "상위 조건/출력", "점수", "비고"],
    [
        ["Parrot (p-Cl)", "top-1 NaH/DMF; top-2 NaH/DMSO; top-3 t-BuOK/DMSO", "-1.0490 / -2.1376 / -2.8721",
         "온도 미제공, 촉매 열 비어 있음. 점수 조건 순위"],
        ["ASKCOS (p-Cl)", "top-1 DMSO/NaH, 340.68 K (67.53 °C); top-3 DMSO/t-BuOK, 352.26 K (79.11 °C)",
         "0.0610 / 0.0194", "ranking score; 온도만 반환"],
        ["RXN Yields (p-Cl)", "표준화 -0.8438 → 공개 전체 통계 기반 근사 34.36%", "-0.8438",
         "정확한 훈련 분할 scaler 아님; 특허 87–90%와 불일치"],
    ],
    widths_cm=[3.4, 6.4, 3.2, 7.2],
    font_size=8.2,
)
caption("표 5. p-클로로 대안의 조건·수율 상세.")

h2("3-2. N,N-dimethyl 3단계 대안")
body("AiZynthFinder의 순위 출력에는 N,N-dimethyl 아미노 케톤에서 시작해 "
     "환원, p-F O-arylation, N-demethylation을 거치는 3단계 변형이 포함됩니다. "
     "1·2단계는 주 경로의 환원과 아릴 에터화에 대응하지만, 3단계 N-demethylation은 "
     "분해 시약과 부산물을 포함하지 않은 형식 입력입니다.", space_after=4)

add_table(
    ["단계", "반응물 → 생성물", "Parrot top-1", "ASKCOS top-1", "RXN Yields(표준화 → 근사)", "해석/상태"],
    [
        ["1",
         "`CN(C)CCC(=O)c1ccccc1` → `CN(C)CCC(O)c1ccccc1`\n(N,N-dimethyl amino ketone → 알코올)",
         "NaBH₄/MeOH, -1.4400",
         "EtOH/NaBH₄, 273.39 K (0.24 °C), 0.0256",
         "0.7222 → 약 76.08%",
         "환원 단계; ASKCOS 첫 단계 온도는 0 °C 부근이라 화학적 재검토 필요"],
        ["2",
         "`CN(C)CCC(O)c1ccccc1` + `Fc1ccc(C(F)(F)F)cc1` → `CN(C)CCC(Oc1ccc(C(F)(F)F)cc1)c1ccccc1`\n(N,N-dimethyl O-aryl 플루옥세틴)",
         "NaH/DMF, -1.6741",
         "DMSO/NaH, 331.89 K (58.74 °C), 0.0771",
         "-0.8442 → 약 34.35%",
         "O-arylation; 주 경로 2단계와 유사"],
        ["3",
         "`CN(C)CCC(Oc1ccc(C(F)(F)F)cc1)c1ccccc1` → `CNCCC(Oc1ccc(C(F)(F)F)cc1)c1ccccc1`\n(N-demethylation, 형식 입력)",
         "NH₃/MeOH, -2.7580",
         "MeOH만, 334.36 K (61.21 °C), 0.0117",
         "0.3448 → 약 66.03%",
         "분해 시약/부산물이 없는 불완전 입력; 조건/수율로 해석하지 않음"],
    ],
    widths_cm=[1.2, 4.0, 3.0, 3.6, 3.6, 4.6],
    font_size=7.8,
    header_size=8.2,
)
caption("표 6. N,N-dimethyl 3단계 대안의 조건·수율. 3단계는 불완전한 형식 입력이므로 예측값이 아님.")

body("1·2단계는 주 경로와 유사한 환원/O-arylation이지만, 3단계는 N-demethylation 시약과 "
     "부산물이 빠진 형식 입력입니다. 따라서 이 대안은 1·2단계까지만 화학적으로 해석되며, "
     "전체 경로 수율이나 최종 후보 근거로는 사용하지 않습니다. "
     "주 2단계 경로가 이 보고서의 주 경로입니다.", space_after=6)

# ---------------------------------------------------------------------------
# 4. Comparison and literature
# ---------------------------------------------------------------------------
h1("4. 결과 비교와 문헌 근거")
body("모델 점수는 서로 다른 척도이므로 직접 비교하지 않았습니다. "
     "Parrot과 ASKCOS는 조건 순위 점수, RXN Yields는 표준화된 회귀 출력입니다. "
     "온도는 ASKCOS만 제공하며 Parrot은 이 설정에서 온도를 예측하지 않았습니다.", space_after=4)

add_table(
    ["항목", "Parrot", "ASKCOS Context", "RXN Yields", "일치/불일치"],
    [
        ["1단계 케톤 환원",
         "NaBH₄/메탄올(top-1), 점수 -1.5630",
         "메탄올만(59.68 °C, 0.0206); THF/LiAlH₄(17.05 °C, 0.0134)",
         "0.4875 → 약 69.83%",
         "환원 반응과 환원제 제안은 겹침. ASKCOS top-1은 환원제가 빠져 불완전"],
        ["2단계 p-F 아릴 에터화",
         "NaH/DMSO(top-1), 점수 -1.3494",
         "NaH/DMSO(64.83 °C, 0.0755); KOH/DMSO(94.94 °C, 0.0359)",
         "-0.7264 → 약 37.49%",
         "NaH/DMSO 상위안이 문헌의 기존 경로와 겹침. ASKCOS 대안은 KOH"],
        ["2′단계 p-Cl 아릴 에터화",
         "NaH/DMF(top-1), NaH/DMSO, t-BuOK/DMSO",
         "NaH/DMSO(67.53 °C, 0.0610); t-BuOK/DMSO(79.11 °C, 0.0194)",
         "-0.8438 → 약 34.36%",
         "염기·용매 후보가 문헌과 일부 겹침. Parrot top-1 용매는 DMF로 문헌 NMP와 다름"],
    ],
    widths_cm=[3.2, 3.6, 4.2, 3.4, 5.4],
    font_size=8.0,
    header_size=8.4,
)
caption("표 7. 모델 간 조건·수율 비교. 점수는 모델별 순위/표준화 값이며 확률이 아님.")

add_table(
    ["출처/문헌 경로", "조건", "생성물 형태/수율", "이 보고서와의 관계"],
    [
        ["WO1994000416A1, lines 118–121: 기존 p-F/NaH/DMSO 경로",
         "p-fluorobenzotrifluoride + N-methyl 아미노 알코올, NaH/DMSO",
         "fluoxetine hydrochloride, 63%; 취급 위험 지적",
         "Parrot/ASKCOS의 p-F 상위 조건과 닮았으나, 문헌은 수율·안전 한계를 제시"],
        ["WO1994000416A1, Example 1: p-Cl/KOH/DMSO 대안",
         "p-chlorobenzotrifluoride, KOH/DMSO, 100 °C, 10 h",
         "fluoxetine hydrochloride, 87%",
         "p-Cl 대안의 염기/용매 후보(KOH/DMSO)와 겹침. ASKCOS top-2와 비교 가능"],
        ["US5166437A, Example 2: p-Cl/t-BuOK/NMP 대안",
         "N-methyl 아미노 알코올, p-chlorobenzotrifluoride, t-BuOK/NMP, 80 °C, 6 h",
         "fluoxetine free base, 90%",
         "Parrot top-3의 t-BuOK와 염기가 겹치나 용매는 NMP; 자유 염기 기준"],
        ["Perrine et al., J. Chem. Educ. 1998: 교육용 3단계 흐름",
         "3-dimethylaminopropiophenone을 NaBH₄로 환원 후 p-chlorobenzotrifluoride와 SNAr",
         "교육용 보고(직접 수율 인용 아님)",
         "질소 치환이 N,N-디메틸이고 NMP 중간체가 필요해 AI 1단계의 직접 수율 근거로 사용할 수 없음"],
    ],
    widths_cm=[4.0, 4.4, 3.8, 7.8],
    font_size=8.0,
    header_size=8.4,
)
caption("표 8. 문헌 대조. 문헌값은 서로 다른 출발물질·조건·염 형태의 실험 보고값이며, "
        "AI 단계별 예측값이나 하나의 경로 전체 수율로 대체하지 않음.")

body("비교 결론: 경로는 타당하고, 2단계의 NaH/DMSO는 문헌의 기존 p-F 경로와 겹칩니다. "
     "p-Cl 대안은 KOH/DMSO와 t-BuOK/NMP 문헌 조건과 염기·용매 일부에서 겹칩니다. "
     "다만 ASKCOS 1단계 상위안은 환원제가 빠졌고, Parrot은 온도·촉매 정보가 제한적이며, "
     "RXN Yields의 p-Cl 34.36%는 특허 87–90%와 크게 다릅니다. "
     "이 불일치는 반응 수율이 낮다는 증거가 아니라, 근사 통계·낮은 R²·도메인 한계 때문에 "
     "이 체크포인트의 p-Cl 예측을 신뢰하기 어렵다는 모델 한계로 해석합니다.", space_after=4)

body("문헌값은 염 형태와 조건이 달라 직접 합산할 수 없습니다. "
     "WO Example 1은 hydrochloride 87%, US5166437A는 free base 90%, 기존 p-F 경로는 hydrochloride 63%입니다. "
     "따라서 ‘플루옥세틴 전체 수율’을 하나로 제시하거나, AI 단계 수율 26.2%/24.0%와 문헌 87–90%를 같은 척도로 비교하지 않습니다.", space_after=6)

# ---------------------------------------------------------------------------
# 5. Failures, limits, and confirmation table
# ---------------------------------------------------------------------------
h1("5. 예측 실패, 불일치, 성능 및 한계")
add_table(
    ["항목", "실패/미제공", "원인/설명", "해석 영향", "대응/상태"],
    [
        ["ASKCOS 1단계 상위안", "조건 불완전", "top-1은 메탄올만 제시하고 환원제가 없음. top-4 THF/LiAlH₄는 저온",
         "1단계 조건을 그대로 사용할 수 없음", "완전한 환원제 조합을 추가 검토/확인 필요"],
        ["DRFP", "미실행/미제공", "체크포인트가 Buchwald–Hartwig용이며 XGBoost 3.2.0 직렬화 오류",
         "플루옥세틴 수율 교차 검증 불가", "적합 데이터로 재학습 또는 호환 체크포인트 확보 후 사용"],
        ["RXN Yields 정확한 scaler", "미확보", "공식 Box 다운로드가 시작되지 않아 훈련 분할 파일을 받지 못함",
         "69.83/37.49/34.36은 근사치", "파일 확보 후 scaler 계산·재산출"],
        ["RXN Yields 성능", "제한", "체크포인트 평가 R² ≈ 0.1945, 근사 통계 사용",
         "개별 반응 예측의 정확도 보장 없음", "모델 한계 사례로 기록"],
        ["p-Cl 수율 불일치", "모델 예측과 문헌 불일치", "34.36% vs 특허 87–90%",
         "낮은 실험 수율의 증거로 해석하면 안 됨", "모델 한계/도메인 외 추정으로 표시"],
        ["Parrot 온도/촉매", "미제공", "설정에서 온도 예측 꺼짐; 일부 촉매 열 비어 있음",
         "조건 완전성/온도 비교 제한", "미제공으로 표시; 필요 시 온도 예측 설정 확인"],
        ["AiZynthFinder stock", "상업적 가용성 미확인", "ZINC 내부 파일 기준 in_stock",
         "실제 구매/공급 가능성과 다름", "재고 판정은 내부 파일 기준으로 한정"],
        ["입체화학", "미지정", "입력이 라세미체/무지정 SMILES",
         "거울상 조성/재현성 결론 불가", "특정 거울상 이성질체 분석은 범위 밖"],
        ["실험 검증/ADMET/최종 후보", "미수행", "계산 예측만 수행",
         "실험적 효능/안전성/최종 선정 결론 불가", "실험 및 후속 필터 필요"],
        ["문헌 비교 가능성", "비교 주의", "염 형태(HCl/free base), 출발물질, 조건이 다름",
         "수율을 직접 합산/비교하면 왜곡", "조건·형태·출처를 함께 기록"],
        ["SynthEx", "실패/유효 경로 없음", "diverse: 2개 route builder 오류 + 1개 불완전 경로(Critic blocking); constrained/canonical: routes 단계 add_bond/add_group 오류",
         "유효 플루옥세틴 경로 추가 없음", "실패 사례로 기록; 그래프 연산/attachment 검증 후 재실행"],
        ["N,N-dimethyl 3단계", "3단계 입력 불완전", "N-demethylation 형식 입력에 분해 시약/부산물 없음",
         "1·2단계만 해석 가능; 전체 수율/최종 후보 근거 불가", "3단계 반응식 보완 후 재평가"],
    ],
    widths_cm=[3.0, 3.0, 4.4, 4.2, 5.4],
    font_size=8.0,
    header_size=8.4,
)
caption("표 9. 실패/미제공/한계와 대응.")

body("성능 해석: RXN Yields의 기존 평가 R²는 약 0.19로 제한적이며, "
     "근사 역변환은 공개 전체 통계의 평균/표준편차를 사용하므로 훈련 분할과 분포가 다를 수 있습니다. "
     "점수 크기나 순위를 실험 성공으로 해석하지 않습니다. "
     "AiZynthFinder의 state score와 route 수도 검색 정책의 결과이며, "
     "Parrot/ASKCOS의 조건 추천은 최적 실험 처방이 아닙니다. "
     "따라서 이 보고서의 모든 수율은 ‘근사 AI 예측’ 또는 ‘문헌 보고값’으로만 표기했습니다.", space_after=6)

h2("확인 사항")
add_table(
    ["번호", "구분", "항목", "현재 기록", "확인 필요/처리", "상태"],
    [
        ["1", "누락", "RXN Yields 정확한 훈련 분할 scaler", "Box 다운로드 실패; 전체 통계 평균 56.841559/표준편차 26.642160 사용",
         "`milligram_train_random_split.tsv` 확보 후 SHA-256 확인, `extract_yield_scaler.py`로 재계산", "확인 필요"],
        ["2", "누락/범위", "DRFP 플루옥세틴 수율", "Buchwald–Hartwig 체크포인트, XGBoost 3.2.0 직렬화 오류",
         "적합 라벨 데이터로 재학습 또는 호환 체크포인트/환경 확보", "미제공/확인 필요"],
        ["3", "모순", "p-Cl 수율 34.36% vs 문헌 87–90%", "근사 AI 예측 vs 서로 다른 조건의 문헌 실험값",
         "불일치를 모델 한계로 기록; 실험 수율로 대체하지 않음", "불일치/모델 한계"],
        ["4", "불완전", "ASKCOS 1단계 top-1에 환원제 없음", "메탄올만(59.68 °C); THF/LiAlH₄는 17.05 °C",
         "완전한 환원제 조합/온도 확인", "불완전/확인 필요"],
        ["5", "미제공", "Parrot 온도/촉매", "온도 예측 꺼짐; 일부 촉매 열 비어 있음",
         "온도 예측 설정/촉매 정보 확인", "미제공"],
        ["6", "비교 주의", "문헌 염 형태/조건 차이", "HCl 63/87%, free base 90%",
         "형태·조건·출발물질을 함께 기록", "비교 주의"],
        ["7", "미수행", "실험 검증/ADMET/최종 후보", "계산 예측만 수행",
         "실험 및 후속 필터/선정 필요", "미수행"],
        ["8", "가정", "근사 단계 수율의 단순 곱 26.2%/24.0%", "독립·동일 척도 가정",
         "참고용으로만 사용; 실험 전체 수율과 비교하지 않음", "참고용"],
        ["9", "실행 조건", "`/api/model/default`=solar-pro4 vs 작성 모델=solar-mini-4-5#max", "기본 모델은 작성에만 사용하지 않음",
         "선택 방법(세션/`/report` 설정)을 기록", "확인"],
        ["10", "컨텍스트", "작성 전 창 64,250/524,288, compacted true/count 1", "컴팩션 후 측정값",
         "컴팩션 전 이력은 창에 없음; 필요 시 별도 기록", "기록 완료"],
        ["11", "실패/미제공", "SynthEx 3회 실행", "diverse 2/3 실패 + 1 불완전; constrained/canonical routes 단계 실패",
         "유효 경로 없음; 그래프 연산/attachment 검증 후 재실행", "미제공/실패"],
        ["12", "불완전", "N,N-dimethyl 3단계 N-demethylation", "분해 시약/부산물 없는 형식 입력",
         "반응식 보완 후 조건/수율 재평가", "불완전/확인 필요"],
    ],
    widths_cm=[1.4, 2.4, 4.0, 4.6, 5.4, 2.6],
    font_size=7.8,
    header_size=8.2,
)
caption("표 10. 확인 사항: 누락/모순/불명확 항목과 처리.")

# ---------------------------------------------------------------------------
# 6. Conclusion
# ---------------------------------------------------------------------------
h1("6. 종합 결론과 우선 검토 경로")
body("예측 경로는 라세미체 플루옥세틴의 핵심 변환(케톤 환원과 아릴 에터화)을 포착했고, "
     "2단계의 NaH/DMSO는 문헌의 기존 p-F 경로와 겹칩니다. "
     "p-Cl 대안은 KOH/DMSO와 t-BuOK/NMP 문헌 조건과 염기·용매 일부에서 겹칩니다. "
     "그러나 ASKCOS 1단계 상위안의 환원제 누락, Parrot의 온도/촉매 제한, "
     "RXN Yields의 근사 통계와 낮은 R², p-Cl 34.36%와 문헌 87–90%의 불일치는 "
     "예측을 그대로 실험 처방으로 채택하지 말아야 함을 보여줍니다. "
     "SynthEx는 3회 실행 모두 유효 경로를 제공하지 못했고, N,N-dimethyl 대안의 3단계는 "
     "불완전한 형식 입력이므로 각각 실패/미제공/불완전으로 기록합니다.", space_after=4)

body("우선 검토 경로는 다음과 같습니다. "
     "① p-Cl/KOH/DMSO 100 °C 10 h(hydrochloride 87%) 또는 ② p-Cl/t-BuOK/NMP 80 °C 6 h(free base 90%)를 "
     "문헌 기반 대안으로 두고, 실제 출발물질·염 형태·스케일·순도를 확인합니다. "
     "③ p-F/NaH/DMSO는 문헌 63%(hydrochloride)와 취급 위험이 있으므로 안전성 검토 후 제한적으로 검토합니다. "
     "④ 1단계는 NaBH₄/MeOH와 LiAlH₄/THF(저온) 중 환원제·온도·기질 용해도 관점에서 확인하고, "
     "ASKCOS 상위안의 불완전한 조건을 보완합니다. "
     "⑤ 이후 실제 수율/순도/염 형태를 측정하고, 필요 시 ADMET/물성 필터와 최종 후보 선정을 진행합니다. "
     "⑥ N,N-dimethyl 3단계는 3단계 반응식을 보완해 재평가하고, SynthEx 실패는 "
     "그래프 연산/attachment 검증 후 재실행 여부를 결정합니다.", space_after=4)

add_table(
    ["우선순위", "경로/확인", "근거", "다음 확인", "주의"],
    [
        ["1", "p-Cl/KOH/DMSO 100 °C 10 h (HCl 87%)", "WO1994000416A1 Example 1; ASKCOS KOH/DMSO 후보",
         "실제 출발물질, 염 형태, 스케일, 순도/수율", "KOH/DMSO 고온 안전/용매 취급"],
        ["2", "p-Cl/t-BuOK/NMP 80 °C 6 h (free base 90%)", "US5166437A Example 2; Parrot t-BuOK 후보",
         "NMP 사용/회수, 염 형태, 스케일", "t-BuOK/NMP 조건 안전/폐기물"],
        ["3", "p-F/NaH/DMSO (HCl 63%)", "기존 문헌 경로; Parrot/ASKCOS 상위안",
         "안전성 검토 후 제한적 실험", "취급 위험; 문헌 수율 63%"],
        ["4", "1단계 환원: NaBH₄/MeOH vs LiAlH₄/THF", "Parrot top-1; ASKCOS top-4 저온안",
         "환원제/온도/기질 용해도/완결성", "ASKCOS top-1은 환원제 없음"],
        ["5", "실험 검증 및 후속 필터", "계산 예측의 한계",
         "수율/순도/염 형태/안전성, ADMET/물성", "예측을 실험 결과로 대체하지 않음"],
        ["6", "모델 개선", "정확한 scaler, DRFP 재학습",
         "파일/데이터 확보 후 재산출/재학습", "개선 전 근사/도메인 한계 유지"],
        ["7", "N,N-dimethyl 3단계 보완", "1·2단계 조건/수율 후보; 3단계 형식 입력 불완전",
         "N-demethylation 반응식/시약/부산물 보완 후 재평가", "3단계 예측값은 사용하지 않음"],
        ["8", "SynthEx 재실행/한계 기록", "3회 실행 모두 유효 경로 없음",
         "그래프 연산/attachment 검증 후 필요 시 재실행", "개선 전 실패/미제공 유지"],
    ],
    widths_cm=[2.0, 4.6, 4.6, 4.4, 4.6],
    font_size=8.0,
    header_size=8.4,
)
caption("표 11. 우선 검토 경로와 다음 확인 사항.")

body("이 보고서는 중간 보고서이므로 최종 후보/순위/ADMET 결과를 제시하지 않습니다. "
     "실험적 검증, 독성/임상, 상업적 제조성은 범위 밖이며, "
     "모델 예측이 실험적 효능이나 안전성을 입증하지 않습니다.", space_after=6)

# ---------------------------------------------------------------------------
# 7. Final check
# ---------------------------------------------------------------------------
h1("7. 최종 점검")
add_table(
    ["점검 항목", "결과"],
    [
        ["물질명과 구조(SMILES) 일치", "일치: 라세미체 플루옥세틴, free base, 입체화학 미지정"],
        ["모든 모델 결과에 모델명/출처/실행 정보", "경로/조건/수율 결과에 모델·파일·설정 기재; DRFP는 미사용, SynthEx는 실패로 명시"],
        ["미제공 정보를 추측으로 채우지 않음", "Parrot 온도/촉매, ASKCOS 불완전 조건, DRFP 미실행, SynthEx 실패/미제공, N,N-dimethyl 3단계 불완전 입력을 표시"],
        ["예측과 문헌/실험 사실 구분", "수율은 ‘근사 AI 예측’ 또는 ‘문헌 보고값’으로 표기; SynthEx/N,N-dimethyl은 실패/불완전으로 표기; 실험 미수행 명시"],
        ["단계별 조건/수율 제공 여부 표시", "표 4/5/6(경로/대안)과 표 7/9/10(비교/실패/확인)에 제공/미제공/불일치 표시"],
        ["SynthEx/N,N-dimethyl 결과 반영", "SynthEx 3회 실패/미제공과 N,N-dimethyl 3단계 불완전 입력을 표 7/9/10에 기록; 최종 점검에서도 실패/불완전으로 표시"],
        ["20쪽 이내/간결성", "이 보고서는 20쪽 이내로 작성(표/그림 포함)"],
        ["작성 모델/variant/컨텍스트 조건 기록", "표 1에 Solar Mini 4.5 max, context/output, 컴팩션 상태, 선택 방법 기록"],
    ],
    widths_cm=[6.0, 10.8],
    font_size=9,
)
caption("표 12. 보고서 최종 점검.")

# ---------------------------------------------------------------------------
# References
# ---------------------------------------------------------------------------
h1("참고문헌")
refs = [
    "AiZynthFinder 4.4.1 (MolecularAI/aizynthfinder), commit 21ff546d5f22331b078390a2f12dc04defc3f39c; `data/results/aizynthfinder/fluoxetine.json`, `data/logs/aizynthfinder_fluoxetine.log`.",
    "Parrot (wangxr0526/Parrot), commit 0fb2325567e21011589641544e32427c8244e2a9; `models/parrot.md`; `data/results/parrot/*.csv`.",
    "ASKCOS Context Recommender v2 FP (mlpds_mit/askcosv2/context_recommender), commit d3422bf7681d6dd62abec214ac2ddbb319d6031f; `models/askcos_context_recommender.md`; `data/results/askcos_context/*.json`.",
    "rxn4chemistry/rxn_yields, commit d9e6b87ce1b881978490d68bfc00021e3b48127a; checkpoint `uspto_milligram_random_test_epochs_2_pretrained/checkpoint-30204-epoch-2`; `models/rxn_yields.md`; `data/results/rxn_yields/*.json`.",
    "DRFP (reymond-group/drfp); `models/drfp.md`; `drfp/notebooks/buchwald_hartwig_model.pkl` (플루옥세틴 도메인 아님, 직렬화 오류).",
    "SynthEx (schwallergroup/synthex, submission branch), commit e4ff392ef0e9bdd58799922444901d6e76e5e6fd; `models/synthex.md`; `data/results/synthex/*`.",
    "프로젝트 문서: `skill/SKILL.md`, `docs/yield_model_calibration.md`, `data/results/literature/model_comparison.md`, `data/results/literature/fluoxetine_route_comparison.md`, `models/synthex.md`.",
    "WO1994000416A1, https://patents.google.com/patent/WO1994000416A1/en (lines 118–121 및 Example 1).",
    "US5166437A, https://patents.google.com/patent/US5166437A/en (Example 2).",
    "Perrine et al., J. Chem. Educ. 1998, educational fluoxetine synthesis report, https://chemistry.wilkes.edu/~trujillo/Integrated_Lab/Organic/Prozac/Prozac.pdf.",
    "PubChem CID 3386, https://pubchem.ncbi.nlm.nih.gov/compound/3386.",
]
for i, ref in enumerate(refs, 1):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.left_indent = Cm(0.8)
    p.paragraph_format.first_line_indent = Cm(-0.8)
    r = p.add_run(f"[{i}] ")
    set_run_font(r, size=9.5, bold=True)
    r = p.add_run(ref)
    set_run_font(r, size=9.5)

body("보고서 작성: Solar Mini 4.5 (upstage/solar-mini-4-5, variant max / reasoningEffort max), 2026-12-16. "
     "이 문서는 중간 보고서이며, 최종 보고서가 아닙니다.", size=9, italic=True, color="444444", space_after=0)

doc.save(OUT)
print(f"saved: {OUT}")