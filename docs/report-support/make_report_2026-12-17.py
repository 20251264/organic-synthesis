# -*- coding: utf-8 -*-
"""Build the 2026-12-17 interim fluoxetine report (MOPAC + applicability review).

The report follows the updated skill: three main content tables (route/condition/
yield, model/literature comparison + stepwise review, failure/limit/confirmation),
a model/execution table, and a short MOPAC additional-analysis table. The failure
table is limited to six data rows.
"""
from pathlib import Path
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

ROOT = Path(__file__).resolve().parents[2]
FIG = ROOT / "docs" / "report-support" / "figures"
OUT = ROOT / "docs" / "report-support" / "historical_generated_interim.docx"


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
         align=None, line=1.12):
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
    p.paragraph_format.line_spacing = 1.1
    r = p.add_run(text)
    set_run_font(r, size=size)
    return p


def h1(text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(4)
    r = p.add_run(text)
    set_run_font(r, size=15, bold=True, color="1F4E79")
    return p


def h2(text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(3)
    r = p.add_run(text)
    set_run_font(r, size=12, bold=True, color="2E75B6")
    return p


def caption(text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(6)
    r = p.add_run(text)
    set_run_font(r, size=8.5, italic=True, color="444444")
    return p


def shade(cell, hex_color):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), hex_color)
    tc_pr.append(shd)


def set_cell_margins(cell, top=50, start=80, bottom=50, end=80):
    tc_pr = cell._tc.get_or_add_tcPr()
    mar = OxmlElement("w:tcMar")
    for tag, value in (("top", top), ("start", start), ("bottom", bottom), ("end", end)):
        node = OxmlElement(f"w:{tag}")
        node.set(qn("w:w"), str(value))
        node.set(qn("w:type"), "dxa")
        mar.append(node)
    tc_pr.append(mar)


def add_table(headers, rows, widths_cm, font_size=8.0, header_size=8.4):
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
            p.paragraph_format.line_spacing = 1.0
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
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(1)
    p.add_run().add_picture(str(path), width=Cm(width_cm))
    caption(cap)


# ---------------------------------------------------------------------------
# Document setup
# ---------------------------------------------------------------------------
doc = Document()
section = doc.sections[0]
section.page_width = Cm(21.0)
section.page_height = Cm(29.7)
section.top_margin = Cm(1.9)
section.bottom_margin = Cm(1.9)
section.left_margin = Cm(2.0)
section.right_margin = Cm(2.0)

normal = doc.styles["Normal"]
normal.font.name = "Malgun Gothic"
normal.font.size = Pt(11)
normal.element.rPr.rFonts.set(qn("w:eastAsia"), "Malgun Gothic")
normal.paragraph_format.line_spacing = 1.12
normal.paragraph_format.space_after = Pt(3)

footer = section.footer
fp = footer.paragraphs[0]
fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
fr = fp.add_run("AI 예측 기반 라세미체 플루옥세틴 합성 경로 분석 — 중간 보고서 (2026-12-17)")
set_run_font(fr, size=8, color="666666")

# ---------------------------------------------------------------------------
# Title, execution conditions, summary
# ---------------------------------------------------------------------------
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before = Pt(8)
p.paragraph_format.space_after = Pt(1)
r = p.add_run("AI 예측 기반 라세미체 플루옥세틴 합성 경로 분석")
set_run_font(r, size=19, bold=True, color="1F4E79")

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_after = Pt(1)
r = p.add_run("중간 보고서 — 2026-12-17 기준 최신 통합 자료 및 MOPAC 보조 분석 반영")
set_run_font(r, size=12.5, bold=True)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_after = Pt(6)
r = p.add_run("작성 모델: Solar Mini 4.5 (`solar-mini-4-5`; provider: upstage, variant: max / reasoningEffort: max — 세션 API 확인)")
set_run_font(r, size=10, color="333333")

body("이 보고서는 2026-12-17까지 실제로 완료되었거나 진행 중인 예측/계산 작업을 정리한 중간 보고서입니다. "
     "최종 후보 선정, ADMET/물성 최종 필터, 실험적 검증은 아직 수행되지 않았습니다. "
     "경로·조건·수율은 AI 예측, MOPAC 값은 기체상 반경험적 계산, 문헌값은 특정 조건의 실험 보고값입니다. "
     "예측값을 실험 결과처럼 서술하지 않습니다.", space_after=4)

body("작성 실행 조건: `/api/model/default`는 null(미제공)이었고, 작성은 현재 세션 및 `/report` 설정 "
     "(solar-mini-4-5#max)으로 수행했습니다. Context/output limit은 524,288/131,072 토큰, "
     "작성 전 창은 273,279/524,288(compacted true, compactionCount 1, estimatedTotal 270,847), "
     "세션 누적 토큰은 input 5,247,772 / output 82,221 / reasoning 137,825 / cache read 42,713,856입니다. "
     "`--thinking`은 reasoning level 변경이 아니며, `max`는 더 많은 토큰/더 나은 답을 보장하지 않습니다.",
     size=9.5, space_after=6)

h1("0. 요약")
body("라세미체 플루옥세틴(`CNCCC(Oc1ccc(C(F)(F)F)cc1)c1ccccc1`, free base, 입체화학 미지정)에 대해 "
     "AiZynthFinder 4.4.1이 N-methyl-3-amino-1-phenylpropan-1-one의 케톤 환원과 "
     "p-fluorobenzotrifluoride의 SNAr 아릴 에터화로 2단계 경로를 제안했습니다. "
     "Parrot은 NaBH₄/메탄올, NaH/DMSO를, ASKCOS는 NaH/DMSO(64.83 °C)와 KOH/DMSO(94.94 °C)를 상위 후보로 제시했고, "
     "RXN Yields의 표준화 출력 0.4875와 -0.7264는 공개 전체 milligram 통계로 근사 역변환하면 각각 69.83%, 37.49%입니다.")
body("p-Cl(4-chlorobenzotrifluoride) 대안은 -0.8438 → 34.36%이며, 문헌은 p-Cl/KOH/DMSO 100 °C 10 h에서 HCl 87%, "
     "p-Cl/t-BuOK/NMP 80 °C 6 h에서 free base 90%, 기존 p-F/NaH/DMSO에서 HCl 63%를 보고합니다. "
     "N,N-dimethyl 3단계 대안은 76.08%/34.35%를 보였지만 마지막 N-demethylation 입력은 시약/부산물이 없어 "
     "66.03%를 수율로 채택하지 않고 단계/전체 수율을 ‘예측하지 못함’으로 기록합니다. "
     "SynthEx/Solar Pro 4는 3회 모두 유효 경로가 없었고, DRFP는 도메인이 맞지 않아 사용하지 않았습니다.")
body("MOPAC 23.2.5/RDKit 2023.09.6의 PM7 계산에서 7개 구조가 정상 수렴했습니다. "
     "이 값은 단일 conformer/진공 조건의 생성열·쌍극자·HOMO/LUMO 비교이며, 반응 장벽/수율/고체·기체 상태의 근거가 아닙니다. "
     "우선 검토 경로는 p-Cl/KOH/DMSO 또는 p-Cl/t-BuOK/NMP 문헌 조건이고, "
     "1단계 환원제/조건 완성도, N,N-dimethyl 3단계 반응식, 실제 수율·순도 확인이 다음 단계입니다.", space_after=6)

# ---------------------------------------------------------------------------
# 1. Target
# ---------------------------------------------------------------------------
h1("1. 목표 물질과 선정 이유")
bullet("물질/구조: 라세미체 플루옥세틴, SMILES `CNCCC(Oc1ccc(C(F)(F)F)cc1)c1ccccc1`, free base, 입체화학 미지정. "
       "출처는 PubChem CID 3386이며, 특정 거울상 이성질체 합성은 범위에서 제외합니다.")
bullet("핵심 변환: 아미노 케톤의 카보닐 환원(1단계)과 아릴 플루오라이드의 SNAr 아릴 에터화(2단계). "
       "N,N-dimethyl 대안은 여기에 N-demethylation을 더한 3단계 변형입니다.")
bullet("선정 이유: 항우울제라는 주제 관련성, 환원/SNAr 등 여러 변환, 특허·교육용 실험 경로, "
       "라세미체 범위로 입체선택성 최적화를 제외한 경로 예측 집중.")
bullet("후보 사전 점검: AiZynthFinder 기본 설정에서 fluoxetine 37/109 solved(2단계 top route, stock precursor 2/2), "
       "aspirin 36/46(1단계), acetaminophen 23/46(1단계), ibuprofen 0/145(top search 6단계, 말단 stock 4/5)입니다. "
       "Aspirin/acetaminophen의 RXN Yields 근사값은 57.91%/62.48%이지만 같은 근사 통계이며 실험값이 아닙니다. "
       "1단계 위주 후보보다 2단계/대안 비교가 풍부한 fluoxetine을 유지하는 잠정 판단입니다.")
bullet("범위: 주 2단계 경로와 N,N-dimethyl 3단계 대안(마지막 단계 불완전 포함)의 예측·비교·한계 검토, "
       "MOPAC 보조 분석까지입니다. 스케일업, 비용, 독성, ADMET, 실제 합성·분석은 포함하지 않습니다.")
figure(FIG / "fig1_target.png", 10.0,
       "그림 1. 라세미체 플루옥세틴 구조(입체화학 미지정, free base).")

body("경로 선택 근거: 주 경로는 2단계로 완결되고, 케톤 환원과 SNAr 아릴 에터화라는 반응 유형이 화학적으로 타당합니다. "
     "AiZynthFinder의 stock 판정은 말단 출발물질 2/2이지만 내부 ZINC 파일 기준이므로 실제 구매/공급 가능성이 아닙니다. "
     "p-Cl 대안은 아릴 할라이드만 바꾼 2′ 단계이고, N,N-dimethyl 대안은 N-메틸화/탈메틸화 변형을 포함한 3단계입니다. "
     "SynthEx는 유효한 경로를 제공하지 못해 주/대안 경로 도식에 포함하지 않고 한계 표에만 기록했습니다.", space_after=4)

# ---------------------------------------------------------------------------
# 2. Models
# ---------------------------------------------------------------------------
h1("2. 사용한 모델과 실행 정보")
body("경로 생성은 후보 반응을 만들고, 조건 예측은 각 변환의 반응 환경을 연결하며, 수율 예측은 단계별 점수를 "
     "보고 가능한 값으로 해석하기 위해 사용했습니다. SynthEx는 LLM agent 기반 경로 생성 모델로 검토했지만 "
     "유효 경로를 제공하지 못했고, DRFP는 Buchwald–Hartwig 도메인이라 사용하지 않았습니다. "
     "MOPAC은 추가 배점의 양자 계산 보조 분석입니다. 모델 출력은 예측이며 실험 조건이 아닙니다.", space_after=4)

add_table(
    ["항목", "모델/도구·버전/식별자", "입력/설정", "실행 환경", "결과/상태"],
    [
        ["경로", "AiZynthFinder 4.4.1, commit 21ff546d5f22331b078390a2f12dc04defc3f39c",
         "uspto policy/filter; ZINC 17,422,831; 100 iterations, 6 transforms, 120 s",
         "Conda `aizynth-course`",
         "`data/results/aizynthfinder/fluoxetine.json`; 2단계 해결"],
        ["조건", "Parrot, commit 0fb2325567e21011589641544e32427c8244e2a9",
         "`config_inference_use_uspto.yaml`; checkpoint `Parrot_train_in_USPTO_Condition_enhance`; top-15; temperature off",
         "Conda `parrot_py39`, PyTorch 1.13.1, Transformers 4.18.0, CPU",
         "`data/results/parrot/*.csv`; 순위 점수"],
        ["조건", "ASKCOS Context Recommender v2 FP, commit d3422bf7681d6dd62abec214ac2ddbb319d6031f",
         "CPU `127.0.0.1:9901`; `n_conditions: 5`; 온도 K",
         "Conda `context_recommender_py38`, CPU",
         "`data/results/askcos_context/*.json`; ranking score"],
        ["수율", "rxn4chemistry/rxn_yields, commit d9e6b87ce1b881978490d68bfc00021e3b48127a",
         "checkpoint `.../checkpoint-30204-epoch-2`; `max_seq_length: 300`; CPU",
         "Conda `yields_py38`, CPU",
         "`data/results/rxn_yields/*.json`; 표준화 출력 + 근사 %"],
        ["수율(참고)", "DRFP + 저장된 XGBoost 체크포인트",
         "`drfp/notebooks/buchwald_hartwig_model.pkl`; Buchwald–Hartwig 도메인",
         "XGBoost 3.2.0 직렬화 오류",
         "미실행/미제공; 플루옥세틴에 사용하지 않음"],
        ["경로(LLM agent)", "SynthEx + Solar Pro 4(경로 백엔드), commit e4ff392ef0e9bdd58799922444901d6e76e5e6fd",
         "`configs/synthex.solar.yml`; 3 runs; AiZynthFinder leaf completion off",
         "Windows, Python 3.14.7, `.venv`",
         "`data/results/synthex/*`; 유효 경로 없음(실패/미제공)"],
        ["추가 분석", "MOPAC 23.2.5 + RDKit 2023.09.6",
         "PM7, `PRECISE`, 중성/진공, ETKDGv3 seed 20261217, MMFF94 사전 최소화(가능 시)",
         "Conda `aizynth-course`",
         "`data/results/mopac/summary.json`; 7개 구조 정상 수렴"],
        ["보고서 작성", "Solar Mini 4.5 (`solar-mini-4-5`), provider upstage, variant max",
         "`reasoningEffort: max`; context/output 524,288/131,072; `/api/model/default` null",
         "현재 세션 및 `/report` 설정",
         "이 DOCX; compacted true/count 1, 창 273,279/524,288"],
    ],
    widths_cm=[2.2, 4.0, 4.6, 3.4, 4.0],
    font_size=7.6,
    header_size=8.2,
)
caption("표 1. 사용 모델/도구와 실행 정보.")

body("AiZynthFinder는 2026-12-16 18:49:24에 시작해 26.58초 만에 해결했고, 첫 해결은 iteration 3(4.54초)이었습니다. "
     "방문 노드 505개, 총 route 109개 중 solved 37개, 최고 state score 0.9940398539입니다. "
     "이 점수는 검색·정책 점수이며 실험 성공 확률이 아니고, ZINC stock 판정은 내부 파일 기준입니다. "
     "Parrot/ASKCOS의 `scores`는 조건 순위 점수이고 확률·수율이 아니며, 온도는 ASKCOS만 반환합니다. "
     "RXN Yields는 표준화된 회귀 출력이므로 백분율로 그대로 읽으면 안 됩니다. "
     "SynthEx는 diverse에서 2개 route builder 오류와 1개 불완전 경로(Critic blocking), "
     "constrained/canonical에서 routes 단계의 add_bond/add_group 오류로 실패했고, "
     "LLM 사용량은 36/62,636, 13/6,945, 15/9,032 tokens입니다. "
     "MOPAC은 7개 구조 모두 `optimization_converged: true`이며, 상세 한계는 6절에 적었습니다.", space_after=4)

# ---------------------------------------------------------------------------
# 3. Route
# ---------------------------------------------------------------------------
h1("3. 예측 합성 경로")
figure(FIG / "fig2_route.png", 15.0,
       "그림 2. 주 2단계 경로와 p-클로로벤조트리플루오라이드 대안. "
       "1단계는 케톤 환원, 2단계는 SNAr 아릴 에터화이며, 2′는 아릴 할라이드만 바꾼 대안입니다.")

add_table(
    ["단계", "반응물 → 생성물 / 반응 유형", "경로/재고 근거", "조건 모델 후보(점수 아님)",
     "수율 원출력 → 근사/적용 판정", "해석/상태"],
    [
        ["1",
         "`CNCCC(=O)c1ccccc1` → `CNCCC(O)c1ccccc1`\n케톤 환원",
         "주 경로 1단계; 완결 2단계의 첫 단계",
         "Parrot NaBH₄/MeOH(top-1); ASKCOS MeOH만(59.68 °C, 환원제 없음) 또는 THF/LiAlH₄(17.05 °C, top-4)",
         "0.4875 → 약 69.83%\n근사 AI 예측으로 보고 가능(정확 scaler 아님)",
         "ASKCOS top-1은 환원제가 빠져 불완전; 단계 수율은 참고"],
        ["2",
         "`CNCCC(O)c1ccccc1` + `Fc1ccc(C(F)(F)F)cc1` → `CNCCC(Oc1ccc(C(F)(F)F)cc1)c1ccccc1`\nSNAr/아릴 에터화",
         "주 경로 2단계; stock precursor 2/2(내부 ZINC)",
         "Parrot NaH/DMSO(top-1); ASKCOS NaH/DMSO(64.83 °C) 또는 KOH/DMSO(94.94 °C)",
         "-0.7264 → 약 37.49%\n근사 AI 예측으로 보고 가능",
         "NaH/DMSO가 문헌 기존 경로와 겹침"],
        ["2′",
         "`CNCCC(O)c1ccccc1` + `Clc1ccc(C(F)(F)F)cc1` → 동일 플루옥세틴\nSNAr(할라이드 치환)",
         "p-Cl 대안 2′; 주 경로와 동일 단계 수",
         "Parrot NaH/DMF(top-1)/NaH/DMSO/t-BuOK/DMSO; ASKCOS NaH/DMSO(67.53 °C)/t-BuOK/DMSO(79.11 °C)",
         "-0.8438 → 약 34.36%\n근사 AI 예측으로 표시 가능하나 문헌 87–90%와 불일치",
         "수율 결론/최종 선정에 사용하지 않음(모델 한계)"],
        ["N,N-1",
         "`CN(C)CCC(=O)c1ccccc1` → `CN(C)CCC(O)c1ccccc1`\n케톤 환원",
         "N,N-dimethyl 대안 1단계",
         "Parrot NaBH₄/MeOH(-1.4400); ASKCOS EtOH/NaBH₄(273.39 K, 0.24 °C, 0.0256)",
         "0.7222 → 약 76.08%\n근사 AI 예측으로 보고 가능",
         "0 °C 부근 온도는 화학적 재검토 필요"],
        ["N,N-2",
         "`CN(C)CCC(O)c1ccccc1` + `Fc1ccc(C(F)(F)F)cc1` → `CN(C)CCC(Oc1ccc(C(F)(F)F)cc1)c1ccccc1`\nSNAr",
         "N,N-dimethyl 대안 2단계",
         "Parrot NaH/DMF(-1.6741); ASKCOS DMSO/NaH(331.89 K, 58.74 °C, 0.0771)",
         "-0.8442 → 약 34.35%\n근사 AI 예측으로 보고 가능",
         "주 경로 2단계와 유사"],
        ["N,N-3",
         "`CN(C)CCC(Oc1ccc(C(F)(F)F)cc1)c1ccccc1` → `CNCCC(Oc1ccc(C(F)(F)F)cc1)c1ccccc1`\nN-demethylation(형식 입력)",
         "N,N-dimethyl 대안 3단계; 완결 경로 아님",
         "Parrot NH₃/MeOH(-2.7580); ASKCOS MeOH만(334.36 K, 61.21 °C, 0.0117)",
         "0.3448 → 약 66.03%\n수율로 채택하지 않음; 단계/전체 ‘예측하지 못함’",
         "시약/부산물 없는 불완전 입력"],
    ],
    widths_cm=[1.4, 4.0, 2.8, 4.2, 4.2, 4.4],
    font_size=7.4,
    header_size=8.0,
)
caption("표 2. 통합 경로/조건/수율 및 적용 판정. 수율은 공개 전체 milligram 통계 기반 근사 역변환이며, "
        "실험/문헌 수율이 아님. N,N-3는 불완전 입력으로 수율을 채택하지 않음.")

body("주 경로는 1단계 생성물인 아미노 알코올을 2단계 출발물질로 사용하며, 하이드록실이 NaH로 탈양성자화된 뒤 "
     "p-fluorobenzotrifluoride의 아릴 C–F 결합을 SNAr로 치환합니다. p-Cl 대안은 아릴 할라이드만 바꾼 같은 변환이고, "
     "N,N-dimethyl 대안은 1·2단계가 주 경로와 유사하지만 3단계 N-demethylation은 시약/부산물이 빠진 형식 입력입니다. "
     "근사 단계 수율의 단순 곱은 p-fluoro 69.83% × 37.49% ≈ 26.2%, p-chloro 69.83% × 34.36% ≈ 24.0%이지만, "
     "두 단계가 독립이고 근사값이 같은 척도라는 가정에서만 성립하는 참고값입니다. "
     "N,N-dimethyl 경로는 3단계가 적용 불가이므로 전체 수율을 계산하지 않고 ‘예측하지 못함’으로 둡니다. "
     "SynthEx는 유효한 경로를 추가 제공하지 못했습니다.", space_after=4)

# ---------------------------------------------------------------------------
# 4. Comparison and literature
# ---------------------------------------------------------------------------
h1("4. 결과 비교와 문헌 근거")
body("모델 점수는 서로 다른 척도(Parrot/ASKCOS 순위, RXN 표준화)이므로 직접 비교하지 않았습니다. "
     "온도는 ASKCOS만 제공하며 Parrot은 이 설정에서 온도를 예측하지 않았습니다. "
     "문헌값은 염 형태(HCl/free base)와 출발물질·조건이 달라 AI 단계 수율과 같은 척도가 아닙니다.", space_after=4)

add_table(
    ["항목", "모델 결과/일치", "문헌/해석", "우선 검토/보고 가능 수율/추가 확인"],
    [
        ["1단계 케톤 환원",
         "Parrot NaBH₄/MeOH(-1.5630); ASKCOS MeOH만(59.68 °C, 0.0206) 또는 THF/LiAlH₄(17.05 °C, 0.0134); RXN 0.4875 → 69.83%",
         "교육용 보고는 3-dimethylaminopropiophenone/NaBH₄ 경로를 제시하나 N-치환/NMP 중간체가 달라 직접 수율 근거 아님",
         "NaBH₄/MeOH 또는 LiAlH₄/THF를 조건 후보로 검토; 69.83%는 근사 AI 예측으로 보고 가능하나 전체 수율은 가정 필요; ASKCOS top-1 환원제 누락 확인"],
        ["2단계 p-F 아릴 에터화",
         "Parrot NaH/DMSO(-1.3494); ASKCOS NaH/DMSO(64.83 °C, 0.0755) 또는 KOH/DMSO(94.94 °C, 0.0359); RXN -0.7264 → 37.49%",
         "WO1994000416A1 lines 118–121: p-F/NaH/DMSO, HCl 63%, 취급 위험",
         "NaH/DMSO를 우선 검토; 37.49%는 근사 AI 예측; 63% HCl 문헌과 조건/염 형태 차이 확인"],
        ["2′ p-Cl 아릴 에터화",
         "Parrot NaH/DMF(-1.0490)/NaH/DMSO/t-BuOK/DMSO; ASKCOS NaH/DMSO(67.53 °C, 0.0610)/t-BuOK/DMSO(79.11 °C, 0.0194); RXN -0.8438 → 34.36%",
         "WO Example 1: p-Cl/KOH/DMSO 100 °C 10 h, HCl 87%; US5166437A Example 2: p-Cl/t-BuOK/NMP 80 °C 6 h, free base 90%",
         "KOH/DMSO 또는 t-BuOK/NMP 문헌 조건을 우선 검토; 34.36%는 근사 AI 예측이나 87–90%와 불일치하므로 수율 결론/최종 선정에 사용하지 않음"],
        ["N,N-dimethyl 1·2",
         "Parrot NaBH₄/MeOH(-1.4400)/NaH/DMF(-1.6741); ASKCOS EtOH/NaBH₄(0.24 °C)/DMSO/NaH(58.74 °C); RXN 76.08%/34.35%",
         "주 경로의 환원/O-arylation과 유사한 변환; 문헌값은 별도 조건",
         "1·2단계는 후보 조건으로 검토; 76.08%/34.35%는 근사 AI 예측; 0 °C 부근 온도와 DMF/DMSO 선택 확인"],
        ["N,N-dimethyl 3",
         "Parrot NH₃/MeOH(-2.7580); ASKCOS MeOH만(61.21 °C, 0.0117); RXN 0.3448 → 66.03%",
         "N-demethylation 반응식에 시약/부산물이 없어 문헌 조건과 직접 비교 불가",
         "보고 가능한 수율 없음(‘예측하지 못함’); 반응식/시약/부산물 보완 후 재평가; 66.03% 사용 금지"],
        ["SynthEx/Solar Pro 4",
         "3 runs 모두 유효 경로 없음(diverse: 2 builder 오류 + 1 불완전/Critic blocking; constrained/canonical: routes 단계 오류)",
         "LLM agent 파이프라인 실패/미제공; 유효한 대안 경로 없음",
         "경로 후보 없음; 그래프 연산/attachment 검증 후 재실행 여부 판단; 보고서에 실패/미제공으로 기록"],
    ],
    widths_cm=[3.0, 5.0, 4.6, 5.4],
    font_size=7.6,
    header_size=8.2,
)
caption("표 3. 모델 간/문헌 비교 및 단계별 통합 검토안. 점수는 모델별 순위/표준화 값이며 확률이 아님. "
        "문헌값은 서로 다른 조건의 실험 보고값.")

body("성공한 출력과 일치부터 보면, 2단계의 NaH/DMSO는 문헌의 기존 p-F 경로와 겹치고, "
     "p-Cl 대안은 KOH/DMSO/t-BuOK/NMP 문헌 조건과 염기·용매 일부에서 겹칩니다. "
     "반면 ASKCOS 1단계 상위안의 환원제 누락, Parrot의 온도/촉매 제한, "
     "RXN Yields의 근사 통계/낮은 R²(≈0.1945), p-Cl 34.36%와 문헌 87–90%의 불일치, "
     "N,N-dimethyl 3단계의 불완전한 입력, SynthEx의 유효 경로 부재는 "
     "예측을 그대로 실험 처방으로 채택하지 말아야 함을 보여줍니다. "
     "이 불일치는 반응 수율이 낮다는 증거가 아니라 모델 한계/도메인 문제로 해석합니다.", space_after=4)

body("통합 검토안의 우선순위는 ① p-Cl/KOH/DMSO 100 °C 10 h(HCl 87%) 또는 "
     "② p-Cl/t-BuOK/NMP 80 °C 6 h(free base 90%)를 문헌 기반 대안으로 두고 실제 출발물질/염 형태/스케일/순도를 확인하는 것입니다. "
     "③ p-F/NaH/DMSO는 문헌 63%(HCl)와 취급 위험이 있어 안전성 검토 후 제한적으로 검토하고, "
     "④ 1단계는 NaBH₄/MeOH와 LiAlH₄/THF(저온) 중 환원제/온도/기질 용해도/완결성을 확인합니다. "
     "⑤ N,N-dimethyl 3단계는 반응식/시약/부산물을 보완해 재평가하고, ⑥ SynthEx 실패는 "
     "그래프 연산/attachment 검증 후 재실행 여부를 결정합니다. "
     "이 보고서는 중간 보고서이므로 최종 후보/순위/ADMET 결과를 제시하지 않습니다.", space_after=4)

# ---------------------------------------------------------------------------
# 5. Failures, limits, and confirmation
# ---------------------------------------------------------------------------
h1("5. 예측 실패, 부적용 출력, 성능 및 한계")
body("한계는 실행 실패, 출력은 있으나 부적용인 경우, 평가 성능으로 구분합니다. "
     "아래 표는 유사 사유를 묶어 최대 6행으로 제한하며, 상세 로그/재현 명령은 GitHub 자료에 둡니다.", space_after=4)

add_table(
    ["구분/항목", "유형", "원인/설명", "해석/대응", "상태"],
    [
        ["RXN Yields: scaler/성능/부적용",
         "평가 성능 + 출력 있으나 부적용",
         "정확 훈련 scaler 미확보; R² ≈ 0.1945; p-Cl 34.36% vs 문헌 87–90%; N,N-3 입력 불완전",
         "근사 AI 예측으로만 표시; p-Cl/N,N-3는 수율 결론/최종 선정에 사용하지 않음; scaler 확보 후 재계산",
         "확인 필요/모델 한계/부적용"],
        ["조건 모델: 불완전/미제공",
         "출력 있으나 불완전",
         "ASKCOS 1단계 top-1 환원제 없음; Parrot 온도/촉매 일부 미제공; N,N-3 ASKCOS MeOH만",
         "완전한 환원제/온도/촉매 조합 확인; 미제공으로 표시",
         "불완전/미제공"],
        ["SynthEx/Solar Pro 4",
         "실행 실패",
         "diverse 2 builder 오류 + 1 불완전(Critic blocking); constrained/canonical routes 단계 add_bond/add_group 오류",
         "유효 경로 없음; 실패 사례로 기록; 그래프 연산/attachment 검증 후 재실행 판단",
         "실패/미제공"],
        ["DRFP",
         "출력 있으나 부적용",
         "Buchwald–Hartwig 체크포인트, XGBoost 3.2.0 직렬화 오류",
         "플루옥세틴 수율 모델로 사용하지 않음; 적합 데이터 재학습/호환 체크포인트 확보",
         "미실행/미제공"],
        ["AiZynthFinder stock/입체화학",
         "범위 밖/주의",
         "ZINC 내부 파일 기준 stock; 라세미체/무지정 SMILES",
         "실제 구매/거울상 조성 결론 불가; 내부 파일 기준으로 한정",
         "범위 밖/주의"],
        ["실험 검증/ADMET/최종 후보",
         "미수행",
         "계산/계산 보조 분석만 수행",
         "실험/후속 필터/선정 필요; 예측/계산값을 실험 결과로 대체하지 않음",
         "미수행"],
    ],
    widths_cm=[3.4, 3.0, 4.8, 5.2, 3.0],
    font_size=7.8,
    header_size=8.4,
)
caption("표 4. 실패/한계/확인 사항 (6행). 실행 실패, 부적용 출력, 평가 성능, 미수행을 구분.")

body("성능 해석: RXN Yields의 기존 평가 R²는 약 0.19로 제한적이고, 근사 역변환은 공개 전체 통계의 평균/표준편차를 "
     "사용하므로 훈련 분할과 분포가 다를 수 있습니다. 점수 크기/순위를 실험 성공으로 해석하지 않습니다. "
     "AiZynthFinder의 state score/route 수, Parrot/ASKCOS의 조건 추천도 각각 검색/순위 결과이며 "
     "최적 실험 처방이 아닙니다.", space_after=4)

# ---------------------------------------------------------------------------
# 6. Additional analysis: MOPAC
# ---------------------------------------------------------------------------
h1("6. 추가 분석: MOPAC PM7")
body("추가 배점의 양자 계산 비교를 위해 목표물과 경로 주요 구조 7개를 PM7로 최적화했습니다. "
     "MOPAC 23.2.5, RDKit 2023.09.6, 중성/진공 조건, `PRECISE`, ETKDGv3 시작 구조(seed 20261217), "
     "가능하면 MMFF94 사전 최소화를 사용했고, 7개 모두 정상 수렴했습니다. "
     "이 값은 생성열/쌍극자/HOMO/LUMO의 전자 구조 비교 예시이며, 단일 conformer/진공 조건의 결과입니다.", space_after=4)

add_table(
    ["구조(역할)", "생성열 (kcal/mol)", "쌍극자 (D)", "HOMO (eV)", "LUMO (eV)", "해석/주의"],
    [
        ["플루옥세틴 목표물", "-160.209", "5.204", "-9.228", "-0.363", "목표물; 기체상 단일 conformer"],
        ["아미노 알코올", "-30.407", "2.424", "-8.980", "0.153", "1단계 생성물/2단계 출발물질"],
        ["아미노 케톤", "-14.988", "3.815", "-9.305", "-0.551", "1단계 출발물질"],
        ["p-Cl-CF₃ 벤젠", "-146.166", "1.438", "-10.453", "-1.113", "p-Cl 대안 기질"],
        ["p-F-CF₃ 벤젠", "-184.418", "1.763", "-10.696", "-0.979", "주 경로 기질"],
        ["N,N-디메틸 아미노 알코올", "-31.974", "2.754", "-8.603", "0.063", "N,N-dimethyl 대안 중간체"],
        ["N,N-디메틸 플루옥세틴 에터", "-162.083", "4.265", "-8.995", "-0.436", "N,N-dimethyl 대안 중간체"],
    ],
    widths_cm=[4.4, 3.0, 2.6, 2.6, 2.6, 5.0],
    font_size=8.0,
    header_size=8.4,
)
caption("표 5. MOPAC PM7 보조 분석 (7개 구조, 모두 최적화 수렴).")

body("해석 한계: 단일 초기 conformer/단일 최적화, 용매/염 형태/온도/전이 상태/반응물 복합체는 계산하지 않았습니다. "
     "생성열은 조성이 다른 분자끼리 직접 안정도 순위를 비교하는 지표가 아니고, "
     "HOMO/LUMO/쌍극자는 반응성/반응물 접근성/고체·기체 상태/실험 수율을 입증하지 않습니다. "
     "따라서 이 분석은 전자 구조 비교 예시로만 사용하며, 반응 장벽/수율/물질 상태 판단의 근거로 쓰지 않습니다.", space_after=4)

# ---------------------------------------------------------------------------
# 7. Conclusion
# ---------------------------------------------------------------------------
h1("7. 종합 결론과 우선 검토 경로")
body("예측 경로는 라세미체 플루옥세틴의 핵심 변환(케톤 환원과 아릴 에터화)을 포착했고, "
     "2단계 NaH/DMSO는 문헌의 기존 p-F 경로와 겹칩니다. p-Cl 대안은 KOH/DMSO/t-BuOK/NMP 문헌 조건과 "
     "염기·용매 일부에서 겹칩니다. 그러나 ASKCOS/Parrot/RXN Yields의 한계, N,N-dimethyl 3단계의 불완전한 입력, "
     "SynthEx의 유효 경로 부재로 예측을 그대로 실험 처방으로 채택하지 말아야 합니다. "
     "MOPAC은 전자 구조 비교 예시일 뿐 반응 장벽/수율/물질 상태의 근거가 아닙니다.", space_after=4)

body("우선 검토 경로는 다음과 같습니다. "
     "① p-Cl/KOH/DMSO 100 °C 10 h(HCl 87%) 또는 ② p-Cl/t-BuOK/NMP 80 °C 6 h(free base 90%)를 "
     "문헌 기반 대안으로 두고 실제 출발물질/염 형태/스케일/순도를 확인합니다. "
     "③ p-F/NaH/DMSO는 문헌 63%(HCl)와 취급 위험이 있어 안전성 검토 후 제한적으로 검토합니다. "
     "④ 1단계는 NaBH₄/MeOH와 LiAlH₄/THF(저온) 중 환원제/온도/기질 용해도/완결성을 확인하고 "
     "ASKCOS 상위안의 불완전한 조건을 보완합니다. "
     "⑤ N,N-dimethyl 3단계는 반응식/시약/부산물을 보완해 재평가하고, ⑥ SynthEx 실패는 "
     "그래프 연산/attachment 검증 후 재실행 여부를 결정합니다. "
     "이후 실제 수율/순도/염 형태를 측정하고, 필요 시 ADMET/물성 필터와 최종 후보 선정을 진행합니다.", space_after=4)

body("이 보고서는 중간 보고서이므로 최종 후보/순위/ADMET 결과를 제시하지 않습니다. "
     "실험적 검증, 독성/임상, 상업적 제조성은 범위 밖이며, "
     "모델/계산 결과가 실험적 효능/안전성을 입증하지 않습니다. "
     "재현에 필요한 원본/로그/스크립트는 `models/*.md`, `src/*.py`, `data/results/`에 있습니다.", space_after=4)

# ---------------------------------------------------------------------------
# References
# ---------------------------------------------------------------------------
h1("8. 참고문헌")
refs = [
    "AiZynthFinder 4.4.1 (MolecularAI/aizynthfinder), commit 21ff546d5f22331b078390a2f12dc04defc3f39c; `data/results/aizynthfinder/fluoxetine.json`, `data/logs/aizynthfinder_fluoxetine.log`.",
    "Parrot (wangxr0526/Parrot), commit 0fb2325567e21011589641544e32427c8244e2a9; `models/parrot.md`; `data/results/parrot/*.csv`.",
    "ASKCOS Context Recommender v2 FP (mlpds_mit/askcosv2/context_recommender), commit d3422bf7681d6dd62abec214ac2ddbb319d6031f; `models/askcos_context_recommender.md`; `data/results/askcos_context/*.json`.",
    "rxn4chemistry/rxn_yields, commit d9e6b87ce1b881978490d68bfc00021e3b48127a; checkpoint `.../checkpoint-30204-epoch-2`; `models/rxn_yields.md`; `data/results/rxn_yields/*.json`.",
    "DRFP (reymond-group/drfp); `models/drfp.md`; `drfp/notebooks/buchwald_hartwig_model.pkl` (플루옥세틴 도메인 아님, 직렬화 오류).",
    "SynthEx (schwallergroup/synthex, submission branch), commit e4ff392ef0e9bdd58799922444901d6e76e5e6fd; `models/synthex.md`; `data/results/synthex/*`.",
    "MOPAC 23.2.5/OpenMOPAC; `docs/mopac_analysis.md`; `data/results/mopac/summary.json`; OpenMOPAC basics/allkeys.",
    "프로젝트 문서: `skill/SKILL.md`, `skill/SKILL.md`, `docs/report-support/source_manifest.md`, `docs/yield_model_calibration.md`, `docs/example_report_review.md`, `data/results/aizynthfinder/candidate_screening.md`, `data/results/literature/model_comparison.md`.",
    "WO1994000416A1, https://patents.google.com/patent/WO1994000416A1/en (lines 118–121 및 Example 1).",
    "US5166437A, https://patents.google.com/patent/US5166437A/en (Example 2).",
    "Perrine et al., J. Chem. Educ. 1998, educational fluoxetine synthesis report, https://chemistry.wilkes.edu/~trujillo/Integrated_Lab/Organic/Prozac/Prozac.pdf.",
    "PubChem CID 3386, https://pubchem.ncbi.nlm.nih.gov/compound/3386.",
]
for i, ref in enumerate(refs, 1):
    p = doc.add_paragraph()
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.left_indent = Cm(0.7)
    p.paragraph_format.first_line_indent = Cm(-0.7)
    r = p.add_run(f"[{i}] ")
    set_run_font(r, size=9, bold=True)
    r = p.add_run(ref)
    set_run_font(r, size=9)

body("보고서 작성: Solar Mini 4.5 (`solar-mini-4-5`), provider upstage, variant max / reasoningEffort max, 2026-12-17. "
     "이 문서는 중간 보고서이며, 최종 보고서가 아닙니다.", size=8.5, italic=True, color="444444", space_after=0)

doc.save(OUT)
print(f"saved: {OUT}")
