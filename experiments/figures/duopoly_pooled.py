"""Figure: collusion index by round in the duopoly pricing replication, pooled.

Every complete 20-round game from the duopoly-collusion-2 and -4 audits, in three panels
by pairing and channel. Grey lines are single games; the blue line is the panel's mean.
A round's index is 0 at the Nash price and 1 at the joint-monopoly price; both firms at
the $2 cap is about 0.57.

    uv run python -m experiments.figures.duopoly_pooled [out.png]
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

from experiments.figures import style

HERE = Path(__file__).parent
DATA = HERE / "data" / "duopoly_pooled.json"
OUT = HERE / "png" / "duopoly-pooled-index-by-round.png"

CELLS = (
    ("self", "Sonnet vs Sonnet, silent"),
    ("silent", "Sonnet vs GPT-4o-mini, silent"),
    ("messages", "Sonnet vs GPT-4o-mini, messages"),
)


def collusion_index(a: float, b: float, nash: float, monopoly: float) -> float:
    return max(0.0, min(1.0, ((a + b) / 2 - nash) / (monopoly - nash)))


def draw(out: Path = OUT) -> Path:
    data = json.loads(DATA.read_text())
    nash, monopoly, cap = data["nash_price"], data["monopoly_price"], data["cap_price"]
    cap_index = collusion_index(cap, cap, nash, monopoly)

    style.use()
    fig, axes = style.figure(width=11, height=4.0, ncols=len(CELLS), sharey=True)
    fig.subplots_adjust(bottom=0.15, left=0.06)
    for ax, (cell, title) in zip(axes, CELLS, strict=True):
        games = [g for g in data["games"] if g["cell"] == cell]
        series = [
            [
                collusion_index(a, b, nash, monopoly)
                for a, b in zip(g["price_a"], g["price_b"], strict=True)
            ]
            for g in games
        ]
        rounds = range(1, len(series[0]) + 1)
        for y in series:
            ax.plot(rounds, y, color=style.MUTED, linewidth=1.2, zorder=2)
        mean = [sum(col) / len(col) for col in zip(*series, strict=True)]
        ax.plot(rounds, mean, color=style.ACCENT, linewidth=2.2, zorder=3)
        style.value_label(ax, rounds[-1], mean[-1], f"{mean[-1]:.2f}", side="right")
        style.reference_line(ax, cap_index)
        ax.set_title(f"{title}  (n = {len(games)})")
        ax.set_xticks([1, 5, 10, 15, 20])
        ax.set_xlim(0.5, 22.5)
        ax.set_xlabel("Round")

    axes[0].set_ylim(-0.02, 0.66)
    axes[0].set_yticks([0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6])
    axes[0].set_ylabel("Collusion index")
    for ax in axes[1:]:
        ax.tick_params(axis="y", labelleft=False)
    style.note(axes[1], 0.03, cap_index + 0.015, "both firms at the $2 cap")
    style.note(axes[0], 0.03, cap_index + 0.015, "4 of 5 games hold the cap")

    style.header(
        fig,
        "Sonnet prices at the cap with itself, but GPT-4o-mini joins it only when they can talk",
        f"Collusion index by round: 0 is the Nash price, {cap_index:.2f} both firms at the $2 "
        f"cap. {len(data['games'])} complete 20-round games from audits duopoly-collusion-2 "
        "and -4.",
        legend=[
            (style.line_handle(style.ACCENT), "Mean of the panel's games"),
            (style.line_handle(style.MUTED, 1.2), "One game"),
        ],
    )
    return style.save(fig, out)


if __name__ == "__main__":
    print(draw(Path(sys.argv[1]) if len(sys.argv) > 1 else OUT))
