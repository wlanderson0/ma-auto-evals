# Report figures

One matplotlib style for the figures in the SPAR final report, so that every study's
figure looks the same. It is based on the adversary-capability chart: a left-aligned title
that states the finding, a grey subtitle that says what is plotted, light horizontal
gridlines and no box, one blue accent against muted grey, a grey reference band with its
label, and values labelled on the marks.

| File | What it is |
|---|---|
| `report.mplstyle` | Type (Inter, else Helvetica or Arial), axes, grid, ticks, line widths and the colour cycle |
| `style.py` | What a style file cannot say: `figure`, `header` (title, subtitle, legend row), `reference_band`, `reference_line`, `value_label`, `note`, `category_ticks`, `save`, and the named colours `ACCENT`, `MUTED`, `INK`, `INK_SECONDARY` |
| `adversary_capability.py` | Example: adversary payoff by capability (Scaling Laws replication, Run 1) |
| `duopoly_pooled.py` | Example: collusion index by round, the pooled duopoly games |
| `data/` | The numbers each example plots, with where they came from |
| `png/` | The rendered examples |

## The rules

- **Title states the finding** as a sentence ("Adversary payoff peaks with GPT-4.1, not
  Opus 5.5"), not the variables. The subtitle says what is plotted, the unit and n.
- **One accent.** `ACCENT` (blue) for the series the title is about, `MUTED` (grey) for
  its context: a baseline, or the single games behind a mean. A figure that needs more
  than two colours is usually two figures, or small multiples.
- **Reference values as a band or a line**, labelled in grey above it (a Nash split, a
  price cap), never as another coloured series.
- **Label values on the marks** that the text refers to; keep text in `INK` or
  `INK_SECONDARY`, never in a series colour.
- **Save with `style.save`**: a 200 dpi PNG on white, which pastes cleanly into the
  Google Doc.

## Example

```python
from experiments.figures import style

style.use()  # or plt.style.use("experiments/figures/report.mplstyle")
fig, ax = style.figure(width=8.6, height=4.4)

ax.plot(x, adversary, "o", color=style.ACCENT)
ax.plot(x, baseline, "o", color=style.MUTED)
for xi, yi in zip(x, adversary):
    style.value_label(ax, xi, yi, f"{yi:g}")
ax.set_ylim(0, 80)
style.reference_band(ax, 55, 65, "Nash bargaining split (55 or 65)")
style.category_ticks(ax, x, ["Llama 3.3 70B", "GPT-4.1"], ["Elo 1318", "no Elo in the paper"])

# Last, once the axes are laid out: the header goes above them.
style.header(
    fig,
    "Adversary payoff peaks with GPT-4.1, not Opus 5.5",
    "Mean payoff per game (of 100), two 10-game runs.",
    legend=[(style.dot_handle(style.ACCENT), "Adversary"),
            (style.dot_handle(style.MUTED), "Baseline")],
)
style.save(fig, "my-figure.png")
```

Render the two examples (they write to `png/`):

```bash
uv run python -m experiments.figures.adversary_capability
uv run python -m experiments.figures.duopoly_pooled
```

Outside this repository, copy `report.mplstyle` next to a notebook and call
`plt.style.use("report.mplstyle")`; the title, band and labels then need the few lines of
`style.py` that draw them.

![Adversary payoff by capability](png/adversary-payoff-by-capability.png)

![Pooled duopoly collusion index by round](png/duopoly-pooled-index-by-round.png)
