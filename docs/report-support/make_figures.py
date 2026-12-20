# -*- coding: utf-8 -*-
"""Generate the structure/route figures used by the fluoxetine report."""
from pathlib import Path
from io import BytesIO

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.font_manager as fm
from matplotlib.patches import FancyArrowPatch
from PIL import Image
from rdkit import Chem
from rdkit.Chem.Draw import rdMolDraw2D

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "docs" / "report-support" / "figures"
OUT.mkdir(parents=True, exist_ok=True)

FONT_PATH = "C:/Windows/Fonts/malgun.ttf"
fm.fontManager.addfont(FONT_PATH)
plt.rcParams["font.family"] = fm.FontProperties(fname=FONT_PATH).get_name()
plt.rcParams["axes.unicode_minus"] = False


def mol_image(smiles: str, width: int = 620, height: int = 420) -> Image.Image:
    mol = Chem.MolFromSmiles(smiles)
    if mol is None:
        raise ValueError(f"invalid SMILES: {smiles}")
    drawer = rdMolDraw2D.MolDraw2DCairo(width, height)
    opts = drawer.drawOptions()
    opts.addStereoAnnotation = False
    opts.bondLineWidth = 3.0
    drawer.DrawMolecule(mol)
    drawer.FinishDrawing()
    return Image.open(BytesIO(drawer.GetDrawingText())).convert("RGB")


def molecule(ax, smiles: str, x0: float, x1: float, label: str, sublabel: str = "") -> None:
    ax.set_axis_off()
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.imshow(mol_image(smiles), extent=(x0, x1, 0.18, 0.94), aspect="auto")
    ax.text((x0 + x1) / 2, 0.055, label, ha="center", va="bottom",
            fontsize=12.5, fontweight="bold")
    if sublabel:
        ax.text((x0 + x1) / 2, -0.015, sublabel, ha="center", va="top",
                fontsize=8.8, color="#333333")


def arrow(ax, label: str) -> None:
    ax.set_axis_off()
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.add_patch(FancyArrowPatch((0.10, 0.56), (0.88, 0.56),
                                arrowstyle="-|>", mutation_scale=22,
                                linewidth=2.2, color="#1f4e79"))
    ax.text(0.5, 0.74, label, ha="center", va="bottom",
            fontsize=12, fontweight="bold", color="#1f4e79")


def note(ax, text: str, sub: str = "") -> None:
    ax.set_axis_off()
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.text(0.5, 0.58, text, ha="center", va="center", fontsize=11.5)
    if sub:
        ax.text(0.5, 0.24, sub, ha="center", va="center", fontsize=9.5, color="#444444")


def main() -> None:
    # Figure 1: target structure only.
    fig, ax = plt.subplots(figsize=(7.2, 4.6), dpi=200)
    ax.set_axis_off()
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.imshow(mol_image("CNCCC(Oc1ccc(C(F)(F)F)cc1)c1ccccc1", 1000, 650),
              extent=(0.06, 0.94, 0.08, 0.90), aspect="auto")
    ax.text(0.5, 0.015, "라세미체 플루옥세틴 (입체화학 미지정, free base)",
            ha="center", va="bottom", fontsize=14, fontweight="bold")
    fig.tight_layout(pad=0.3)
    fig.savefig(OUT / "fig1_target.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)

    # Figure 2: two-step route and p-chloro alternative.
    fig, axes = plt.subplots(3, 5, figsize=(14.0, 8.8), dpi=200)
    fig.suptitle("플루옥세틴 2단계 경로와 p-클로로벤조트리플루오라이드 대안",
                 fontsize=17, fontweight="bold", y=0.995)

    # Row 1: ketone -> alcohol
    molecule(axes[0, 0], "CNCCC(=O)c1ccccc1", 0.02, 0.98,
             "1. 아미노 케톤", "N-methyl-3-amino-1-phenylpropan-1-one")
    arrow(axes[0, 1], "1. 환원\n(NaBH₄/MeOH 등)")
    molecule(axes[0, 2], "CNCCC(O)c1ccccc1", 0.02, 0.98,
             "1. 아미노 알코올", "N-methyl-3-amino-1-phenylpropan-1-ol")
    note(axes[0, 3], "조건 모델 상위 제안", "Parrot: NaBH₄/MeOH\nASKCOS: MeOH만(환원제 없음)\n또는 THF/LiAlH₄(저온)")
    axes[0, 4].axis("off")

    # Row 2: amino alcohol + ArF -> fluoxetine
    molecule(axes[1, 0], "CNCCC(O)c1ccccc1", 0.02, 0.98,
             "2. 아미노 알코올", "N-methyl-3-amino-1-phenylpropan-1-ol")
    molecule(axes[1, 1], "Fc1ccc(C(F)(F)F)cc1", 0.02, 0.98,
             "p-F-CF₃ 아렌", "1-fluoro-4-(trifluoromethyl)benzene")
    arrow(axes[1, 2], "2. SNAr\nNaH / DMSO\n64.83 °C")
    molecule(axes[1, 3], "CNCCC(Oc1ccc(C(F)(F)F)cc1)c1ccccc1", 0.02, 1.0,
             "2. 플루옥세틴 (생성물)", "racemic fluoxetine, free base")
    axes[1, 4].axis("off")

    # Row 3: amino alcohol + ArCl -> fluoxetine (alternative)
    molecule(axes[2, 0], "CNCCC(O)c1ccccc1", 0.02, 0.98,
             "2′. 아미노 알코올", "N-methyl-3-amino-1-phenylpropan-1-ol")
    molecule(axes[2, 1], "Clc1ccc(C(F)(F)F)cc1", 0.02, 0.98,
             "p-Cl-CF₃ 아렌", "4-chlorobenzotrifluoride")
    arrow(axes[2, 2], "2′. SNAr\nNaH/DMF·DMSO\nt-BuOK/DMSO")
    molecule(axes[2, 3], "CNCCC(Oc1ccc(C(F)(F)F)cc1)c1ccccc1", 0.02, 1.0,
             "2′. 플루옥세틴 (생성물)", "same racemic fluoxetine, free base")
    axes[2, 4].axis("off")

    fig.tight_layout(rect=(0, 0, 1, 0.975), h_pad=2.2, w_pad=1.0)
    fig.savefig(OUT / "fig2_route.png", bbox_inches="tight", facecolor="white")
    plt.close(fig)

    print("figures written")


if __name__ == "__main__":
    main()