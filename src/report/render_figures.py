#!/usr/bin/env python3
"""Render the report's figures as PNGs from a target's stored model results.

Reads only files already in the repository and writes one PNG per figure into
the target's report folder. It computes nothing chemical: every number comes
from a stored result file, so a figure can always be traced back to its source.

Figures:
  fig_mopac_frontier.png  frontier orbital levels per structure (MOPAC PM7)
  fig_yield_scores.png    standardized yield output against the conversion
                          statistics, with reported literature yields beside it
  fig_sasa_centers.png    mean solvent-accessible surface area of the reaction
                          centres, grouped by the role each centre plays

Run from the repository root:
  python src/report/render_figures.py --target-dir data/targets/<target-slug>
"""

import argparse
import json
import statistics
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.font_manager as fm  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import FancyBboxPatch, Patch  # noqa: E402

# --- Design tokens -----------------------------------------------------------
# Validated default palette, light surface. Categorical slots are used in their
# fixed order; the blue ramp supplies the two shades of the dumbbell.
SURFACE = "#ffffff"
INK = "#191919"
INK_2 = "#666666"
AXIS = "#c2c2c2"
SERIES = ("#257de0", "#f47230", "#00b894")  # slots 1-3
BLUE_DARK = "#1757ac"
BLUE_LIGHT = "#84b9f3"
BAND = "#eef2f6"

KOREAN_FONTS = (
    "Malgun Gothic",
    "Noto Sans CJK KR",
    "Noto Sans KR",
    "NanumGothic",
    "NanumBarunGothic",
    "AppleGothic",
    "Noto Sans CJK JP",
)


def pick_font() -> str | None:
    """Return the first installed Korean-capable font, or None."""
    installed = {f.name for f in fm.fontManager.ttflist}
    for name in KOREAN_FONTS:
        if name in installed:
            return name
    return None


def setup_style() -> bool:
    """Apply the shared chart style. Returns True if Korean labels are safe."""
    font = pick_font()
    if font:
        plt.rcParams["font.family"] = font
    plt.rcParams.update({
        "figure.facecolor": SURFACE,
        "axes.facecolor": SURFACE,
        "axes.edgecolor": AXIS,
        "axes.labelcolor": INK_2,
        "text.color": INK,
        "xtick.color": INK_2,
        "ytick.color": INK_2,
        "axes.unicode_minus": False,
        "savefig.facecolor": SURFACE,
        "savefig.bbox": "tight",
        "savefig.dpi": 200,
    })
    return font is not None


def recede(ax, axis="x"):
    """Keep grid and axes recessive: one light grid axis, two spines removed."""
    ax.grid(axis=axis, color=AXIS, linewidth=0.6, alpha=0.45)
    ax.set_axisbelow(True)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)


def legend_below(ax, ncol):
    """Place the legend under the plot so it cannot collide with row labels."""
    ax.legend(frameon=False, fontsize=9, labelcolor=INK_2, ncol=ncol,
              loc="upper left", bbox_to_anchor=(0, -0.16 / max(ncol, 1) - 0.08),
              borderaxespad=0, handletextpad=0.5, columnspacing=1.6)


def rounded_bar(ax, y, width, height, color, rounding, aspect):
    """A horizontal bar anchored to the baseline with a rounded data end.

    `rounding` is in x-data units and `aspect` corrects for the axes' aspect so
    the corners read as round rather than as ellipses.
    """
    ax.add_patch(FancyBboxPatch(
        (0, y - height / 2), width, height,
        boxstyle=f"round,pad=0,rounding_size={rounding}",
        linewidth=0, facecolor=color, mutation_aspect=aspect, zorder=2,
    ))


# --- Labels ------------------------------------------------------------------
KO = {
    "mopac_title": "MOPAC PM7 frontier orbital 에너지 준위",
    "mopac_sub": "기체상 단일 conformer 계산. 반응성의 증거가 아니라 정성 비교용.",
    "mopac_x": "궤도 에너지 (eV)",
    "homo": "HOMO",
    "lumo": "LUMO",
    "yield_title": "RXN Yields 표준화 출력의 환산 위치",
    "yield_x": "수율 (%)",
    "ai": "AI 근사 환산값",
    "lit": "문헌 보고 수율",
    "band": "환산 통계 평균 ± 1 표준편차",
    "sasa_title": "반응 중심의 평균 SASA",
    "sasa_sub": "고립 분자 conformer 표면적. 접근 거리·전이상태·속도 계산이 아니다.",
    "sasa_x": "평균 원자 SASA (Å²)",
    "nu": "친핵성 중심",
    "el": "친전자성 중심",
    "lg": "이탈기",
}
EN = {
    "mopac_title": "MOPAC PM7 frontier orbital energy levels",
    "mopac_sub": "Gas-phase single conformer; qualitative comparison only.",
    "mopac_x": "Orbital energy (eV)",
    "homo": "HOMO",
    "lumo": "LUMO",
    "yield_title": "Standardized yield output against the conversion statistics",
    "yield_x": "Yield (%)",
    "ai": "Approximate AI conversion",
    "lit": "Reported literature yield",
    "band": "Conversion mean +/- 1 SD",
    "sasa_title": "Mean SASA of the reaction centres",
    "sasa_sub": "Isolated-molecule conformer surface; not distances or rates.",
    "sasa_x": "Mean atomic SASA (A^2)",
    "nu": "Nucleophilic centre",
    "el": "Electrophilic centre",
    "lg": "Leaving group",
}

# Display names for the structures MOPAC covers, keyed by its `name` field.
MOPAC_NAMES = {
    "fluoxetine_target": ("플루옥세틴 목표물", "Fluoxetine target"),
    "fluoxetine_amino_alcohol": ("아미노 알코올", "Amino alcohol"),
    "fluoxetine_amino_ketone": ("아미노 케톤", "Amino ketone"),
    "p_fluoro_trifluoromethylbenzene": ("p-F 아릴 기질", "p-F aryl substrate"),
    "p_chloro_trifluoromethylbenzene": ("p-Cl 아릴 기질", "p-Cl aryl substrate"),
    "dimethyl_amino_alcohol": ("N,N-디메틸 아미노 알코올", "N,N-dimethyl amino alcohol"),
    "dimethyl_fluoxetine_ether": ("N,N-디메틸 에터", "N,N-dimethyl ether"),
}
# The two substrates the route comparison turns on; labelled directly.
HIGHLIGHT = ("p_fluoro_trifluoromethylbenzene", "p_chloro_trifluoromethylbenzene")


def fig_mopac(summary_path: Path, out: Path, L, ko: bool):
    rows = json.loads(summary_path.read_text(encoding="utf-8"))
    rows = [r for r in rows if r.get("homo_ev") is not None and r.get("lumo_ev") is not None]
    if not rows:
        return None
    rows.sort(key=lambda r: r["lumo_ev"] - r["homo_ev"])

    labels = [MOPAC_NAMES.get(r["name"], (r["name"], r["name"]))[0 if ko else 1] for r in rows]
    fig, ax = plt.subplots(figsize=(7.4, 0.52 * len(rows) + 1.7))
    for i, r in enumerate(rows):
        ax.plot([r["homo_ev"], r["lumo_ev"]], [i, i], color=AXIS, linewidth=2,
                solid_capstyle="round", zorder=1)
        ax.scatter([r["homo_ev"]], [i], s=70, color=BLUE_DARK, zorder=3,
                   edgecolors=SURFACE, linewidths=1.6)
        ax.scatter([r["lumo_ev"]], [i], s=70, color=BLUE_LIGHT, zorder=3,
                   edgecolors=SURFACE, linewidths=1.6)
        if r["name"] in HIGHLIGHT:
            ax.annotate(f"{r['homo_ev']:.2f}", (r["homo_ev"], i), textcoords="offset points",
                        xytext=(0, 10), ha="center", va="bottom", fontsize=8, color=INK)
            ax.annotate(f"{r['lumo_ev']:.2f}", (r["lumo_ev"], i), textcoords="offset points",
                        xytext=(8, 0), ha="left", va="center", fontsize=8, color=INK)

    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels(labels, fontsize=9, color=INK)
    ax.set_xlabel(L["mopac_x"], fontsize=9)
    ax.set_ylim(-0.7, len(rows) - 0.3)
    recede(ax, axis="x")
    ax.spines["left"].set_visible(False)
    ax.tick_params(axis="y", length=0)
    ax.set_title(L["mopac_title"], fontsize=11, color=INK, loc="left", pad=16)
    ax.text(0, 1.02, L["mopac_sub"], transform=ax.transAxes, fontsize=8,
            color=INK_2, va="bottom")
    ax.scatter([], [], s=70, color=BLUE_DARK, label=L["homo"])
    ax.scatter([], [], s=70, color=BLUE_LIGHT, label=L["lumo"])
    legend_below(ax, 2)
    fig.savefig(out)
    plt.close(fig)
    return out


def fig_yields(target: Path, out: Path, L, ko: bool, mean: float, sd: float,
               literature: list[tuple[str, str, float]]):
    preds = json.loads((target / "rxn_yields" / "predictions.json").read_text(encoding="utf-8"))
    if not preds:
        return None
    step_ko = ["1단계 환원", "2단계 O-아릴화"]
    step_en = ["Step 1 reduction", "Step 2 O-arylation"]
    names = step_ko if ko else step_en

    items = []
    for i, p in enumerate(preds):
        z = p["predicted_standardized_yield"]
        label = names[i] if i < len(names) else (f"반응 {i + 1}" if ko else f"Reaction {i + 1}")
        items.append((label, z * sd + mean, z))
    lit = [(n_ko if ko else n_en, v) for n_ko, n_en, v in literature]

    rows = [(lbl, pct, z, None) for lbl, pct, z in items] + [(lbl, v, None, v) for lbl, v in lit]
    fig, ax = plt.subplots(figsize=(7.4, 0.55 * len(rows) + 1.9))
    ax.axvspan(mean - sd, mean + sd, color=BAND, zorder=0, label=L["band"])
    ax.axvline(mean, color=AXIS, linewidth=1.4, zorder=1)

    for i, (lbl, value, z, is_lit) in enumerate(rows):
        color = SERIES[1] if is_lit is not None else SERIES[0]
        ax.scatter([value], [i], s=110, color=color, zorder=3,
                   edgecolors=SURFACE, linewidths=1.8)
        text = f"{value:.1f}%" if z is None else f"{value:.1f}%  ({z:+.2f}\u03c3)"
        ax.annotate(text, (value, i), textcoords="offset points", xytext=(11, 0),
                    ha="left", va="center", fontsize=8.5, color=INK)

    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([r[0] for r in rows], fontsize=9, color=INK)
    ax.set_xlabel(L["yield_x"], fontsize=9)
    ax.set_xlim(0, 108)
    ax.set_ylim(-0.7, len(rows) - 0.3)
    recede(ax, axis="x")
    ax.spines["left"].set_visible(False)
    ax.tick_params(axis="y", length=0)
    ax.set_title(L["yield_title"], fontsize=11, color=INK, loc="left", pad=16)
    sub = (f"평균 {mean:.2f}%, 표준편차 {sd:.2f}%. 문헌값은 조건·염 형태가 달라 같은 수율이 아니다."
           if ko else
           f"Mean {mean:.2f}%, SD {sd:.2f}%. Literature values are not matched conditions.")
    ax.text(0, 1.02, sub, transform=ax.transAxes, fontsize=8, color=INK_2, va="bottom")
    ax.scatter([], [], s=110, color=SERIES[0], label=L["ai"])
    ax.scatter([], [], s=110, color=SERIES[1], label=L["lit"])
    legend_below(ax, 3)
    fig.savefig(out)
    plt.close(fig)
    return out


def fig_sasa(target: Path, out: Path, L, ko: bool):
    path = target / "discovery_studio" / "accessibility_metrics.json"
    if not path.is_file():
        return None
    data = json.loads(path.read_text(encoding="utf-8"))

    # Mean SASA per (molecule, centre), taken over that molecule's conformers.
    centres: dict[tuple[str, str], list[float]] = {}
    for mol in data.get("molecules", []):
        for m in mol.get("metrics", []):
            key = (mol["name"], m["reactive_atom_symbol"])
            centres.setdefault(key, []).append(m["reactive_atom_sasa_A2"])

    # Role of each centre in the route, and how to label it.
    plan = [
        (("amino_ketone", "C"), "el", "1단계 카보닐 C", "Step 1 carbonyl C"),
        (("amino_alcohol", "O"), "nu", "2단계 친핵체 O", "Step 2 nucleophile O"),
        (("aryl_fluoride", "C"), "el", "2단계 아릴 ipso C", "Step 2 aryl ipso C"),
        (("aryl_fluoride", "F"), "lg", "2단계 아릴 F", "Step 2 aryl F"),
    ]
    role_color = {"nu": SERIES[0], "el": SERIES[1], "lg": SERIES[2]}
    rows = [(ko and ko_l or en_l, statistics.fmean(centres[key]), role)
            for key, role, ko_l, en_l in plan if key in centres]
    if not rows:
        return None

    fig_h = 0.62 * len(rows) + 1.9
    fig, ax = plt.subplots(figsize=(7.4, fig_h))
    x_max = max(r[1] for r in rows) * 1.22
    y_lo, y_hi = -0.7, len(rows) - 0.3
    ax.set_xlim(0, x_max)
    ax.set_ylim(y_lo, y_hi)

    height = 0.46
    rounding = x_max * 0.009
    aspect = ((y_hi - y_lo) / fig_h) / (x_max / 7.4)
    for i, (lbl, value, role) in enumerate(rows):
        rounded_bar(ax, i, value, height, role_color[role], rounding, aspect)
        ax.annotate(f"{value:.2f}", (value, i), textcoords="offset points",
                    xytext=(8, 0), ha="left", va="center", fontsize=9, color=INK)

    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([r[0] for r in rows], fontsize=9, color=INK)
    ax.set_xlabel(L["sasa_x"], fontsize=9)
    recede(ax, axis="x")
    ax.spines["left"].set_visible(False)
    ax.tick_params(axis="y", length=0)
    ax.set_title(L["sasa_title"], fontsize=11, color=INK, loc="left", pad=16)
    ax.text(0, 1.02, L["sasa_sub"], transform=ax.transAxes, fontsize=8,
            color=INK_2, va="bottom")
    seen = []
    for _, _, role in rows:
        if role not in seen:
            seen.append(role)
    ax.legend(handles=[Patch(facecolor=role_color[r], edgecolor="none", label=L[r])
                       for r in seen],
              frameon=False, fontsize=9, labelcolor=INK_2, ncol=len(seen),
              loc="upper left", bbox_to_anchor=(0, -0.16 / max(len(seen), 1) - 0.08),
              borderaxespad=0, handletextpad=0.5, columnspacing=1.6)
    fig.savefig(out)
    plt.close(fig)
    return out


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--target-dir", required=True,
                       help="data/targets/<target-slug>")
    parser.add_argument("--mopac-summary", default="data/results/mopac/summary.json")
    parser.add_argument("--output-dir", default=None,
                       help="Defaults to <target-dir>/report/figures")
    parser.add_argument("--yield-mean", type=float, default=56.841559,
                       help="Mean of the statistics used to convert the standardized output")
    parser.add_argument("--yield-sd", type=float, default=26.642160,
                       help="Standard deviation of those statistics")
    parser.add_argument("--literature", default=None,
                       help="Reported yields as 'ko label|en label|percent' entries, "
                            "separated by ';'. Omit to draw none.")
    parser.add_argument("--english", action="store_true",
                       help="Force English labels instead of Korean")
    args = parser.parse_args()

    target = Path(args.target_dir)
    if not target.is_dir():
        raise SystemExit(f"target dir not found: {target}")
    out_dir = Path(args.output_dir) if args.output_dir else target / "report" / "figures"
    out_dir.mkdir(parents=True, exist_ok=True)

    has_korean = setup_style()
    ko = has_korean and not args.english
    if not ko and not args.english:
        print("No Korean font found; labelling the figures in English. "
              "Install one of: " + ", ".join(KOREAN_FONTS))
    L = KO if ko else EN

    literature = []
    if args.literature:
        for entry in args.literature.split(";"):
            parts = [p.strip() for p in entry.split("|")]
            if len(parts) != 3:
                raise SystemExit(f"--literature entry must be 'ko|en|percent': {entry}")
            literature.append((parts[0], parts[1], float(parts[2])))

    written = []
    mopac = Path(args.mopac_summary)
    if mopac.is_file():
        written.append(fig_mopac(mopac, out_dir / "fig_mopac_frontier.png", L, ko))
    else:
        print(f"skipped frontier figure: {mopac} not found")

    if (target / "rxn_yields" / "predictions.json").is_file():
        written.append(fig_yields(target, out_dir / "fig_yield_scores.png", L, ko,
                                  args.yield_mean, args.yield_sd, literature))
    else:
        print("skipped yield figure: rxn_yields/predictions.json not found")

    written.append(fig_sasa(target, out_dir / "fig_sasa_centers.png", L, ko))

    for path in [w for w in written if w]:
        print(f"wrote {path}")
    if not any(written):
        raise SystemExit("no figures were written; check the target's result files")


if __name__ == "__main__":
    main()
