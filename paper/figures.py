"""Generate the two figures for the Assay paper."""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

OUT = Path(__file__).resolve().parent / "figures"
OUT.mkdir(exist_ok=True)


def box(ax, x, y, w, h, text, fs=9):
    b = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02",
                       fc="white", ec="#333", lw=1)
    ax.add_patch(b)
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs)


def arch():
    fig, ax = plt.subplots(figsize=(8, 4.5))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")
    comps = [
        ("claimforge\nnumber gate", 4.3),
        ("sciagent\nclaim audit", 3.0),
        ("geoveribench\ndeterministic benchmark", 1.7),
        ("op1-pipeline\nresearch stages", 0.4),
    ]
    for text, y in comps:
        box(ax, 0.3, y, 3.2, 0.9, text)
        ax.annotate("", xy=(4.6, 2.8), xytext=(3.5, y + 0.45),
                    arrowprops=dict(arrowstyle="->", color="#555", lw=1))
    box(ax, 4.6, 2.3, 2.6, 1.0, "Assay\nprotocol + verdict", fs=10)
    ax.annotate("", xy=(8.3, 2.8), xytext=(7.2, 2.8),
                arrowprops=dict(arrowstyle="->", color="#555", lw=1.2))
    box(ax, 8.3, 2.5, 1.5, 0.6, "assay-\nverdict.json", fs=8)
    ax.text(5.9, 0.9, "pass / fail / skip\nskip must give a reason",
            ha="center", fontsize=8, color="#555")
    fig.tight_layout()
    fig.savefig(OUT / "arch.png", dpi=180)
    plt.close(fig)


def bench():
    auditors = ["always PASS", "always REJECT", "sciagent"]
    caught = [0, 5, 5]
    missed = [5, 0, 0]
    false_rej = [0, 9, 2]
    x = range(len(auditors))
    w = 0.25
    fig, ax = plt.subplots(figsize=(7, 3.6))
    ax.bar([i - w for i in x], caught, w, label="REJECT caught", color="#2a6f4e")
    ax.bar(list(x), missed, w, label="missed", color="#b23b3b")
    ax.bar([i + w for i in x], false_rej, w, label="false rejects", color="#c98a2b")
    ax.set_xticks(list(x), auditors)
    ax.set_ylabel("cases")
    ax.set_title("Audit bench: 14 cases (5 REJECT, 4 WARN, 5 PASS)")
    ax.legend(fontsize=8)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(OUT / "bench.png", dpi=180)
    plt.close(fig)


arch()
bench()
print("wrote", OUT / "arch.png", "and", OUT / "bench.png")
