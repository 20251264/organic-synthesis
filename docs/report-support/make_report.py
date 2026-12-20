# -*- coding: utf-8 -*-
"""Build the interim fluoxetine synthesis report as DOCX (concise 5–7 page target).

Numbers come from the repository records. The report is interim: no experimental
validation, ADMET filter, or final candidate selection has been performed.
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
fr = fp.add_run("AI 예측 기반 라세미체 플루옥세틴 합성 경로 분석 — 중간 보고서 (2026-12-16)")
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
r = p.add_run("중간 보고서 — 2026-12-16 기준 실제 수행 및 진행 중 범위")
set_run_font(r, size=12.5, bold=True)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_after = Pt(6)
r = p.add_run("작성 모델: Solar Mini 4.5 (provider: upstage, model ID: solar-mini-4-5, variant: max / reasoningEffort: max)")
set_run_font(r, size=10, color="333333")

body("이 보고서는 최종 보고서가 아니라 2026-12-16까지 실제로 완료되었거나 진행 중인 예측 작업을 정리한 중간 보고서입니다. "
     "최종 후보 선정, ADMET/물성 최종 필터, 실험적 검증은 아직 수행되지 않았습니다. "
     "경로·조건·수율 값은 AI 예측이고, 문헌값은 특정 조건의 실험 보고값입니다.", space_after=6)

h2("보고서 작성 실행 조건")
add_table(
    ["항목", "기록"],
    [
        ["작성 모델", "Solar Mini 4.5 (upstage/solar-mini-4-5), variant max, reasoningEffort max"],
        ["모델 기본/선택", "`/api/model/default`는 solar-pro4를 반환했으나 작성은 현재 세션 및 `/report` 설정(solar-mini-4-5#max)으로 수행"],
        ["Context/output / 창", "524,288/131,072 토큰; 작성 전 measured 64,250/524,288 (compacted true, compactionCount 1)"],
        ["세션 누적 토큰", "input 3,904,562 / output 38,882 / reasoning 98,247 / cache read 24,238,336 (조회 시점)"],
        ["선택 방법/주의", "세션 및 `/report`의 max; `--thinking`은 reasoning level 변경이 아님. `max`는 더 많은 토큰/더 나은 답을 보장하지 않음"],
    ],
    widths_cm=[4.0, 13.0],
    font_size=8.5,
)
caption("표 1. 보고서 작성 실행 조건 (2026-12-16 조회값).")

h1("0. 요약")
body("라세미체 플루옥세틴(`CNCCC(Oc1ccc(C(F)(F)F)cc1)c1ccccc1`, 입체화학 미지정, free base)에 대해 "
     "AiZynthFinder 4.4.1이 N-methyl-3-amino-1-phenylpropan-1-one의 케톤 환원과 "
     "p-fluorobenzotrifluoride의 SNAr 아릴 에터화로 2단계 경로를 제안했습니다. "
     "Parrot은 1단계 NaBH₄/메탄올, 2단계 NaH/DMSO를 상위 조건으로 제안했고, "
     "ASKCOS는 2단계 상위 1위로 NaH/DMSO(64.83 °C), 대안으로 KOH/DMSO(94.94 °C)를 제시했습니다. "
     "RXN Yields의 표준화 출력 0.4875와 -0.7264는 공개 전체 milligram 통계로 근사 역변환하면 각각 69.83%, 37.49%입니다.")
body("p-클로로(4-chlorobenzotrifluoride) 대안은 -0.8438 → 34.36%입니다. "
     "AiZynthFinder의 N,N-dimethyl 3단계 대안은 환원 0.7222 → 76.08%, O-arylation -0.8442 → 34.35%, "
     "형식적 N-demethylation 0.3448 → 66.03%를 보였지만, 마지막 입력은 분해 시약/부산물이 없어 해석하지 않습니다. "
     "문헌은 p-Cl/KOH/DMSO 100 °C 10 h에서 hydrochloride 87%, p-Cl/t-BuOK/NMP 80 °C 6 h에서 free base 90%, "
     "기존 p-F/NaH/DMSO 경로에서 hydrochloride 63%를 보고합니다.")
body("SynthEx/Solar Pro 4는 3회 실행 모두 유효 플루옥세틴 경로를 제공하지 못했고, "
     "DRFP는 Buchwald–Hartwig용 체크포인트라 적용하지 않았습니다. "
     "정확한 RXN Yields 훈련 분할 scaler는 확보하지 못했습니다. "
     "우선 검토 경로는 p-Cl/KOH/DMSO 또는 p-Cl/t-BuOK/NMP 문헌 조건이며, "
     "1단계 환원제/조건 완성도, 안전성, 실제 수율·순도 확인이 다음 단계입니다. "
     "실험 검증, ADMET 필터, 최종 후보 선정은 미수행입니다.", space_after=6)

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
bullet("범위: 주 2단계 경로와 N,N-dimethyl 3단계 대안(마지막 단계 불완전 포함)의 예측·비교·한계 검토까지입니다. "
       "스케일업, 비용, 독성, ADMET, 실제 합성·분석은 포함하지 않습니다.")
figure(FIG / "fig1_target.png", 10.0,
       "그림 1. 라세미체 플루옥세틴 구조(입체화학 미지정, free base).")

# ---------------------------------------------------------------------------
# 2. Models
# ---------------------------------------------------------------------------
h1("2. 사용한 모델과 실행 정보")
body("경로 생성은 후보 반응을 만들고, 조건 예측은 각 변환의 반응 환경(촉매·용매·염기·온도)을 연결하며, "
     "수율 예측은 단계별 점수를 단위가 있는 참고값으로 해석하기 위해 사용했습니다. "
     "SynthEx는 LLM agent 기반 경로 생성 모델로 검토했지만 유효 경로를 제공하지 못했고, "
     "DRFP는 도메인이 맞지 않아 사용하지 않았습니다. 모델 출력은 예측이며 실험 조건이 아닙니다.", space_after=4)

add_table(
    ["항목", "모델·버전/식별자", "입력/설정", "실행 환경", "결과/상태"],
    [
        ["경로", "AiZynthFinder 4.4.1, commit 21ff546d5f22331b078390a2f12dc04defc3f39c",
         "uspto policy/filter; ZINC 17,422,831; 100 iterations, 6 transforms, 120 s",
         "Conda `aizynth-course`",
         "`data/results/aizynthfinder/fluoxetine.json`; 2단계 해결"],
        ["조건", "Parrot, commit 0fb2325567e21011589641544e32427c8244e2a9",
         "`config_inference_use_uspto.yaml`; checkpoint `Parrot_train_in_USPTO_Condition_enhance`; top-15; temperature off",
         "Conda `parrot_py39`, PyTorch 1.13.1, Transformers 4.18.0, CPU",
         "`data/results/parrot/*.csv`; 조건 순위 점수"],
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
        ["보고서 작성", "Solar Mini 4.5 (upstage/solar-mini-4-5), variant max",
         "`reasoningEffort: max`; context/output 524,288/131,072",
         "현재 세션 및 `/report` 설정",
         "이 DOCX; compacted true/count 1"],
    ],
    widths_cm=[2.2, 3.8, 4.6, 3.4, 4.0],
    font_size=7.6,
    header_size=8.2,
)
caption("표 2. 사용 모델과 실행 정보.")

body("AiZynthFinder는 2026-12-16 18:49:24에 시작해 26.58초 만에 해결했고, 첫 해결은 iteration 3(4.54초)이었습니다. "
     "방문 노드 505개, 총 route 109개 중 solved 37개, 최고 state score 0.9940398539입니다. "
     "이 점수는 검색·정책 점수이며 실험 성공 확률이 아니고, ZINC stock 판정은 내부 파일 기준입니다. "
     "Parrot/ASKCOS의 `scores`는 조건 순위 점수이고 확률·수율이 아니며, 온도는 ASKCOS만 반환합니다. "
     "RXN Yields는 표준화된 회귀 출력이므로 백분율로 그대로 읽으면 안 됩니다. "
     "SynthEx는 diverse에서 2개 route builder 오류와 1개 불완전 경로(Critic blocking), "
     "constrained/canonical에서 routes 단계의 add_bond/add_group 오류로 실패했고, "
     "LLM 사용량은 36/62,636, 13/6,945, 15/9,032 tokens입니다. "
     "재현 명령/로그/전체 결과는 `models/*.md`, `src/*.py`, `data/results/`에 보존했습니다.", space_after=4)

# ---------------------------------------------------------------------------
# 3. Route
# ---------------------------------------------------------------------------
h1("3. 예측 합성 경로")
figure(FIG / "fig2_route.png", 15.0,
       "그림 2. 주 2단계 경로와 p-클로로벤조트리플루오라이드 대안. "
       "1단계는 케톤 환원, 2단계는 SNAr 아릴 에터화이며, 2′는 아릴 할라이드만 바꾼 대안입니다.")

add_table(
    ["단계", "반응물 → 생성물", "반응 유형", "예측 조건", "예측 수율(근사 AI)", "해석/상태"],
    [
        ["1",
         "`CNCCC(=O)c1ccccc1` → `CNCCC(O)c1ccccc1`\n(N-methyl amino ketone → alcohol)",
         "케톤 환원",
         "Parrot NaBH₄/MeOH(top-1); ASKCOS MeOH만(59.68 °C, 환원제 없음) 또는 THF/LiAlH₄(17.05 °C, top-4)",
         "0.4875 → 약 69.83%",
         "주 경로 1단계; ASKCOS top-1은 환원제가 빠져 불완전"],
        ["2",
         "`CNCCC(O)c1ccccc1` + `Fc1ccc(C(F)(F)F)cc1` → `CNCCC(Oc1ccc(C(F)(F)F)cc1)c1ccccc1`\n(아미노 알코올 + p-F-CF₃ 아렌 → fluoxetine)",
         "SNAr/아릴 에터화",
         "Parrot NaH/DMSO(top-1); ASKCOS NaH/DMSO(64.83 °C) 또는 KOH/DMSO(94.94 °C)",
         "-0.7264 → 약 37.49%",
         "주 경로 2단계; NaH/DMSO가 문헌 기존 경로와 겹침"],
        ["2′",
         "`CNCCC(O)c1ccccc1` + `Clc1ccc(C(F)(F)F)cc1` → 동일 플루옥세틴\n(아미노 알코올 + 4-chlorobenzotrifluoride)",
         "SNAr/아릴 에터화(할라이드 치환)",
         "Parrot NaH/DMF(top-1)/NaH/DMSO/t-BuOK/DMSO; ASKCOS NaH/DMSO(67.53 °C)/t-BuOK/DMSO(79.11 °C)",
         "-0.8438 → 약 34.36%",
         "p-Cl 대안; 34.36%는 특허 87–90%와 불일치(모델 한계)"],
        ["N,N-1",
         "`CN(C)CCC(=O)c1ccccc1` → `CN(C)CCC(O)c1ccccc1`\n(N,N-dimethyl amino ketone → alcohol)",
         "케톤 환원",
         "Parrot NaBH₄/MeOH(-1.4400); ASKCOS EtOH/NaBH₄(273.39 K, 0.24 °C, 0.0256)",
         "0.7222 → 약 76.08%",
         "대안 1단계; ASKCOS 0 °C 부근 온도는 재검토 필요"],
        ["N,N-2",
         "`CN(C)CCC(O)c1ccccc1` + `Fc1ccc(C(F)(F)F)cc1` → `CN(C)CCC(Oc1ccc(C(F)(F)F)cc1)c1ccccc1`\n(N,N-dimethyl O-aryl fluoxetine)",
         "SNAr/아릴 에터화",
         "Parrot NaH/DMF(-1.6741); ASKCOS DMSO/NaH(331.89 K, 58.74 °C, 0.0771)",
         "-0.8442 → 약 34.35%",
         "대안 2단계; 주 경로 2단계와 유사"],
        ["N,N-3",
         "`CN(C)CCC(Oc1ccc(C(F)(F)F)cc1)c1ccccc1` → `CNCCC(Oc1ccc(C(F)(F)F)cc1)c1ccccc1`\n(N-demethylation, 형식 입력)",
         "N-demethylation(형식)",
         "Parrot NH₃/MeOH(-2.7580); ASKCOS MeOH만(334.36 K, 61.21 °C, 0.0117)",
         "0.3448 → 약 66.03%",
         "분해 시약/부산물이 없는 불완전 입력; 조건/수율로 해석하지 않음"],
    ],
    widths_cm=[1.4, 4.2, 2.4, 4.4, 3.0, 5.0],
    font_size=7.6,
    header_size=8.2,
)
caption("표 3. 통합 경로/조건/수율. 수율은 공개 전체 milligram 통계 기반 근사 역변환이며, "
        "실험/문헌 수율이 아님. 3단계는 불완전한 형식 입력.")

body("1단계 생성물인 아미노 알코올은 2단계 출발물질입니다. 2단계에서 하이드록실이 NaH로 탈양성자화된 뒤 "
     "p-fluorobenzotrifluoride의 아릴 C–F 결합을 SNAr로 치환합니다. p-클로로 대안은 아릴 할라이드만 바꾼 같은 변환이고, "
     "생성물은 동일한 라세미체 플루옥세틴(free base)입니다. N,N-dimethyl 대안은 1·2단계가 주 경로와 유사하지만, "
     "3단계 N-demethylation은 시약/부산물이 빠진 형식 입력입니다. "
     "근사 단계 수율의 단순 곱은 p-fluoro 69.83% × 37.49% ≈ 26.2%, p-chloro 69.83% × 34.36% ≈ 24.0%이지만, "
     "두 단계가 독립이고 근사값이 같은 척도라는 가정에서만 성립하는 참고값입니다. "
     "SynthEx는 유효한 경로를 추가 제공하지 못했습니다.", space_after=4)

# ---------------------------------------------------------------------------
# 4. Comparison and literature
# ---------------------------------------------------------------------------
h1("4. 결과 비교와 문헌 근거")
body("모델 점수는 서로 다른 척도(Parrot/ASKCOS 순위, RXN 표준화)이므로 직접 비교하지 않았습니다. "
     "온도는 ASKCOS만 제공하며 Parrot은 이 설정에서 온도를 예측하지 않았습니다. "
     "문헌값은 염 형태(HCl/free base)와 출발물질·조건이 달라 AI 단계 수율과 같은 척도가 아닙니다.", space_after=4)

add_table(
    ["항목", "모델 결과(요약)", "문헌/해석", "일치/불일치"],
    [
        ["1단계 케톤 환원",
         "Parrot NaBH₄/MeOH(-1.5630); ASKCOS MeOH만(59.68 °C, 0.0206) 또는 THF/LiAlH₄(17.05 °C, 0.0134); RXN 0.4875 → 69.83%",
         "교육용 보고는 3-dimethylaminopropiophenone/NaBH₄ 경로를 제시하나 N-치환/NMP 중간체가 달라 직접 수율 근거 아님",
         "환원 반응/환원제 제안은 겹침; ASKCOS top-1은 환원제 누락"],
        ["2단계 p-F 아릴 에터화",
         "Parrot NaH/DMSO(-1.3494); ASKCOS NaH/DMSO(64.83 °C, 0.0755) 또는 KOH/DMSO(94.94 °C, 0.0359); RXN -0.7264 → 37.49%",
         "WO1994000416A1 lines 118–121: p-F/NaH/DMSO, HCl 63%, 취급 위험",
         "NaH/DMSO 상위안이 문헌 기존 경로와 겹침; 문헌은 안전/수율 한계 제시"],
        ["2′ p-Cl 아릴 에터화",
         "Parrot NaH/DMF(-1.0490)/NaH/DMSO/t-BuOK/DMSO; ASKCOS NaH/DMSO(67.53 °C, 0.0610)/t-BuOK/DMSO(79.11 °C, 0.0194); RXN -0.8438 → 34.36%",
         "WO Example 1: p-Cl/KOH/DMSO 100 °C 10 h, HCl 87%; US5166437A Example 2: p-Cl/t-BuOK/NMP 80 °C 6 h, free base 90%",
         "염기/용매 일부 겹침; 34.36% vs 87–90% 불일치(모델 한계)"],
        ["N,N-dimethyl 1·2",
         "Parrot NaBH₄/MeOH(-1.4400)/NaH/DMF(-1.6741); ASKCOS EtOH/NaBH₄(0.24 °C)/DMSO/NaH(58.74 °C); RXN 76.08%/34.35%",
         "주 경로의 환원/O-arylation과 유사한 변환; 문헌값은 별도 조건",
         "1·2단계는 해석 가능; 3단계는 불완전"],
        ["N,N-dimethyl 3",
         "Parrot NH₃/MeOH(-2.7580); ASKCOS MeOH만(61.21 °C, 0.0117); RXN 0.3448 → 66.03%",
         "N-demethylation 반응식에 시약/부산물이 없어 문헌 조건과 직접 비교 불가",
         "불완전한 형식 입력; 예측값으로 사용하지 않음"],
        ["SynthEx/Solar Pro 4",
         "3 runs 모두 유효 경로 없음(diverse: 2 builder 오류 + 1 불완전/Critic blocking; constrained/canonical: routes 단계 오류)",
         "LLM agent 파이프라인 실패/미제공; 유효한 대안 경로 없음",
         "실패 사례로 기록; 재실행 전 그래프 연산/attachment 검증 필요"],
    ],
    widths_cm=[3.0, 5.0, 5.0, 4.0],
    font_size=7.8,
    header_size=8.4,
)
caption("표 4. 모델 간/문헌 비교. 점수는 모델별 순위/표준화 값이며 확률이 아님. "
        "문헌값은 서로 다른 조건의 실험 보고값.")

body("비교 결론: 경로는 타당하고 2단계 NaH/DMSO는 문헌의 기존 p-F 경로와 겹칩니다. "
     "p-Cl 대안은 KOH/DMSO/t-BuOK/NMP 문헌 조건과 염기·용매 일부에서 겹칩니다. "
     "다만 ASKCOS 1단계 상위안의 환원제 누락, Parrot의 온도/촉매 제한, "
     "RXN Yields의 근사 통계/낮은 R²(≈0.1945), p-Cl 34.36%와 문헌 87–90%의 불일치는 "
     "예측을 그대로 실험 처방으로 채택하지 말아야 함을 보여줍니다. "
     "이 불일치는 반응 수율이 낮다는 증거가 아니라 모델 한계/도메인 문제로 해석합니다. "
     "N,N-dimethyl 대안의 3단계와 SynthEx 실패도 같은 한계 사례로 기록합니다.", space_after=4)

# ---------------------------------------------------------------------------
# 5. Failures, limits, and confirmation
# ---------------------------------------------------------------------------
h1("5. 예측 실패, 불일치, 성능 및 한계")
add_table(
    ["구분/항목", "실패/미제공/불일치", "원인/설명", "해석/대응", "상태"],
    [
        ["ASKCOS 1단계 top-1", "조건 불완전", "메탄올만 제시하고 환원제 없음; THF/LiAlH₄는 17.05 °C",
         "완전한 환원제 조합/온도 확인 필요", "불완전/확인 필요"],
        ["DRFP", "미실행/미제공", "Buchwald–Hartwig 체크포인트, XGBoost 3.2.0 직렬화 오류",
         "적합 데이터로 재학습/호환 체크포인트 확보", "미제공/확인 필요"],
        ["RXN Yields scaler/성능", "미확보/제한", "Box 다운로드 실패; R² ≈ 0.1945, 근사 통계 사용",
         "파일 확보 후 scaler 재계산; 정확도 보장 없음", "확인 필요/모델 한계"],
        ["p-Cl 수율 불일치", "모델 예측 vs 문헌", "34.36% vs 특허 87–90%",
         "낮은 실험 수율의 증거로 해석하지 않음", "불일치/모델 한계"],
        ["Parrot 온도/촉매", "미제공", "온도 예측 꺼짐; 일부 촉매 열 비어 있음",
         "미제공으로 표시; 필요 시 설정 확인", "미제공"],
        ["AiZynthFinder stock/입체화학", "상업적 가용성/입체 미확인", "ZINC 내부 파일 기준; 라세미체/무지정 SMILES",
         "실제 구매/거울상 조성 결론 불가", "범위 밖/주의"],
        ["SynthEx", "실패/유효 경로 없음", "diverse 2 builder 오류 + 1 불완전(Critic blocking); constrained/canonical routes 단계 오류",
         "실패 사례로 기록; 그래프 연산/attachment 검증 후 재실행 판단", "미제공/실패"],
        ["N,N-dimethyl 3단계", "입력 불완전", "N-demethylation 형식 입력에 시약/부산물 없음",
         "1·2단계만 해석; 반응식 보완 후 재평가", "불완전/확인 필요"],
        ["실험 검증/ADMET/최종 후보", "미수행", "계산 예측만 수행",
         "실험/후속 필터/선정 필요", "미수행"],
        ["문헌 비교 가능성", "비교 주의", "HCl/free base, 출발물질/조건 차이",
         "형태/조건/출처를 함께 기록; 직접 합산 금지", "비교 주의"],
        ["RXN Yields 단순 곱 26.2%/24.0%", "가정/참고용", "독립·동일 척도 가정",
         "실험 전체 수율과 비교하지 않음", "참고용"],
    ],
    widths_cm=[3.2, 3.0, 4.6, 4.6, 3.0],
    font_size=7.8,
    header_size=8.4,
)
caption("표 5. 실패/한계 및 확인 사항. 누락/모순/미제공/불완전/미수행 항목을 구분.")

# ---------------------------------------------------------------------------
# 6. Conclusion
# ---------------------------------------------------------------------------
h1("6. 종합 결론과 우선 검토 경로")
body("예측 경로는 핵심 변환을 포착했고 2단계 NaH/DMSO는 문헌의 기존 p-F 경로와 겹칩니다. "
     "p-Cl 대안은 KOH/DMSO/t-BuOK/NMP 조건과 일부 겹칩니다. "
     "그러나 ASKCOS/Parrot/RXN Yields의 한계, N,N-dimethyl 3단계의 불완전한 입력, "
     "SynthEx의 유효 경로 부재로 예측을 그대로 실험 처방으로 채택하지 말아야 합니다.", space_after=4)

body("우선 검토 경로는 다음과 같습니다. "
     "① p-Cl/KOH/DMSO 100 °C 10 h(HCl 87%) 또는 ② p-Cl/t-BuOK/NMP 80 °C 6 h(free base 90%)를 "
     "문헌 기반 대안으로 두고 실제 출발물질/염 형태/스케일/순도를 확인합니다. "
     "③ p-F/NaH/DMSO는 문헌 63%(HCl)와 취급 위험이 있어 안전성 검토 후 제한적으로 검토합니다. "
     "④ 1단계는 NaBH₄/MeOH와 LiAlH₄/THF(저온) 중 환원제/온도/기질 용해도/완결성을 확인하고 "
     "ASKCOS 상위안의 불완전한 조건을 보완합니다. "
     "⑤ 이후 실제 수율/순도/염 형태를 측정하고, 필요 시 ADMET/물성 필터와 최종 후보 선정을 진행합니다. "
     "⑥ N,N-dimethyl 3단계는 반응식/시약/부산물을 보완해 재평가하고, SynthEx 실패는 "
     "그래프 연산/attachment 검증 후 재실행 여부를 결정합니다.", space_after=4)

body("이 보고서는 중간 보고서이므로 최종 후보/순위/ADMET 결과를 제시하지 않습니다. "
     "실험적 검증, 독성/임상, 상업적 제조성은 범위 밖이며, "
     "모델 예측이 실험적 효능/안전성을 입증하지 않습니다. "
     "재현에 필요한 원본/로그/스크립트는 `models/*.md`, `src/*.py`, `data/results/`에 있습니다.", space_after=4)

# ---------------------------------------------------------------------------
# References
# ---------------------------------------------------------------------------
h1("참고문헌")
refs = [
    "AiZynthFinder 4.4.1 (MolecularAI/aizynthfinder), commit 21ff546d5f22331b078390a2f12dc04defc3f39c; `data/results/aizynthfinder/fluoxetine.json`, `data/logs/aizynthfinder_fluoxetine.log`.",
    "Parrot (wangxr0526/Parrot), commit 0fb2325567e21011589641544e32427c8244e2a9; `models/parrot.md`; `data/results/parrot/*.csv`.",
    "ASKCOS Context Recommender v2 FP (mlpds_mit/askcosv2/context_recommender), commit d3422bf7681d6dd62abec214ac2ddbb319d6031f; `models/askcos_context_recommender.md`; `data/results/askcos_context/*.json`.",
    "rxn4chemistry/rxn_yields, commit d9e6b87ce1b881978490d68bfc00021e3b48127a; checkpoint `.../checkpoint-30204-epoch-2`; `models/rxn_yields.md`; `data/results/rxn_yields/*.json`.",
    "DRFP (reymond-group/drfp); `models/drfp.md`; `drfp/notebooks/buchwald_hartwig_model.pkl` (플루옥세틴 도메인 아님, 직렬화 오류).",
    "SynthEx (schwallergroup/synthex, submission branch), commit e4ff392ef0e9bdd58799922444901d6e76e5e6fd; `models/synthex.md`; `data/results/synthex/*`.",
    "프로젝트 문서: `skill/SKILL.md`, `docs/yield_model_calibration.md`, `data/results/literature/model_comparison.md`, `models/synthex.md`.",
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

body("보고서 작성: Solar Mini 4.5 (upstage/solar-mini-4-5, variant max / reasoningEffort max), 2026-12-16. "
     "이 문서는 중간 보고서이며, 최종 보고서가 아닙니다.", size=8.5, italic=True, color="444444", space_after=0)

doc.save(OUT)
print(f"saved: {OUT}")
