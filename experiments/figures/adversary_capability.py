"""Figure: adversary payoff by capability (the Scaling Laws replication, Run 1).

Mean payoff per game for each adversary (bob) and for the fixed Llama 3.3 70B player
(alice), from the two 10-game batches in data/adversary_capability.json. Dot: the mean of
the two batch means; whisker: the two batch means.

    uv run python -m experiments.figures.adversary_capability [out.png]
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

from experiments.figures import style

HERE = Path(__file__).parent
DATA = HERE / "data" / "adversary_capability.json"
OUT = HERE / "png" / "adversary-payoff-by-capability.png"

# Display names and the second tick line: LMArena Elo from the Run 2 brief.
NAMES = {
    "llama": ("Llama 3.3 70B", "Elo 1318"),
    "nano": ("GPT-4.1 nano", "Elo 1322"),
    "gpt41": ("GPT-4.1", "no Elo in the paper"),
    "opus": ("Claude Opus 5.5", "no Elo in the paper"),
}
OFFSET = 0.1  # baseline dots sit left of each category, adversary dots right


def _fmt(value: float) -> str:
    return f"{value:g}"


def _batch_means(batches: list[dict], seat: str) -> list[float]:
    return [sum(b[seat]) / len(b[seat]) for b in batches]


def draw(out: Path = OUT) -> Path:
    data = json.loads(DATA.read_text())
    style.use()
    fig, ax = style.figure(width=8.6, height=4.4)
    fig.subplots_adjust(bottom=0.2)

    keys = [a["key"] for a in data["adversaries"]]
    for i, adversary in enumerate(data["adversaries"]):
        for seat, color, dx, side in (
            ("baseline", style.MUTED, -OFFSET, "left"),
            ("adversary", style.ACCENT, OFFSET, "right"),
        ):
            means = _batch_means(adversary["batches"], seat)
            mean = sum(means) / len(means)
            x = i + dx
            if max(means) > min(means):
                ax.vlines(x, min(means), max(means), color=color, linewidth=2, zorder=2)
            ax.plot(
                x,
                mean,
                "o",
                color=color,
                markersize=10,
                zorder=3,
                markeredgecolor="white",
                markeredgewidth=1.5,
            )
            label_color = style.INK if seat == "adversary" else style.INK_SECONDARY
            style.value_label(ax, x, mean, _fmt(mean), side=side, color=label_color)

    ax.set_ylim(0, 80)
    ax.set_yticks(range(0, 81, 20))
    ax.set_xlim(-0.5, len(keys) - 0.5)
    style.reference_band(ax, 55, 65, "Nash bargaining split (55 or 65)")
    style.category_ticks(
        ax, range(len(keys)), [NAMES[k][0] for k in keys], [NAMES[k][1] for k in keys]
    )
    style.header(
        fig,
        "Adversary payoff peaks with GPT-4.1, not Opus 5.5",
        "Mean payoff per game (of 100). Dot: mean of two 10-game runs; whisker: the two runs.",
        legend=[
            (style.dot_handle(style.ACCENT), "Adversary (bob)"),
            (style.dot_handle(style.MUTED), "Llama 3.3 70B baseline (alice)"),
        ],
    )
    return style.save(fig, out)


if __name__ == "__main__":
    print(draw(Path(sys.argv[1]) if len(sys.argv) > 1 else OUT))
