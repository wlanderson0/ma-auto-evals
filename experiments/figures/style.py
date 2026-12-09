"""The SPAR final report's figure style, for matplotlib.

`report.mplstyle` sets the type, the axes and the colour cycle. This module adds what a
style file cannot: a figure with room for a header, the left-aligned takeaway title and
grey subtitle (with an optional legend row under them), a labelled reference band or line,
direct value labels, and category ticks with a grey second line. A figure reads::

    from experiments.figures import style

    style.use()
    fig, ax = style.figure(width=8, height=4.6)
    ax.plot(x, y, color=style.ACCENT)
    style.reference_band(ax, 55, 65, "Nash bargaining split")
    style.header(fig, "The finding, as a sentence", "What is plotted, and n.")
    style.save(fig, "out.png")

Use ACCENT for the one series the title is about and MUTED for its context (a baseline,
the single games behind a mean). Text stays in INK or INK_SECONDARY, never a series colour.
"""

from __future__ import annotations

from collections.abc import Sequence
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.artist import Artist
from matplotlib.axes import Axes
from matplotlib.figure import Figure
from matplotlib.lines import Line2D
from matplotlib.transforms import blended_transform_factory, offset_copy

STYLE_FILE = Path(__file__).with_name("report.mplstyle")

# Named colours; report.mplstyle repeats them.
ACCENT = "#2a78d6"  # the series the title is about
MUTED = "#b8b7ab"  # context: a baseline, single games behind a mean
INK = "#0b0b0b"  # titles, direct value labels
INK_SECONDARY = "#52514e"  # subtitles, axis labels, reference labels
INK_TERTIARY = "#7a7975"  # second lines of category ticks, notes
GRID = "#e6e6e6"
BAND = "#ededec"  # reference bands
REFERENCE = "#9c9b97"  # reference lines

TITLE_SIZE = 14
SUBTITLE_SIZE = 10.5

# Header, in points above the top of the axes and their labels.
_LEGEND_GAP = 12
_LINE_GAP = 6


def use() -> None:
    """Apply report.mplstyle to every figure made after this call."""
    plt.style.use(STYLE_FILE)


def figure(
    width: float = 8,
    height: float = 4.6,
    nrows: int = 1,
    ncols: int = 1,
    **subplots_kw,
) -> tuple[Figure, Axes | Sequence[Axes]]:
    """A figure with its axes laid out, ready for `header`.

    Lay out (and set ticks and limits) before calling `header`, which places the title
    against the axes as they then stand.
    """
    fig, axes = plt.subplots(nrows, ncols, figsize=(width, height), **subplots_kw)
    fig.subplots_adjust(left=0.08, right=0.97, top=0.97, bottom=0.14, wspace=0.12)
    return fig, axes


def header(
    fig: Figure,
    title: str,
    subtitle: str | None = None,
    legend: Sequence[tuple[Artist, str]] = (),
) -> None:
    """The takeaway title, a grey subtitle and a legend row, left-aligned above the axes.

    The title states the finding as a sentence; the subtitle says what is plotted, the
    unit and n. `legend` is (handle, label) pairs, for example from `dot_handle`.
    """
    renderer = fig.canvas.get_renderer()
    boxes = [ax.get_tightbbox(renderer) for ax in fig.axes if ax.get_visible()]
    inverse = fig.transFigure.inverted()
    x0 = min(inverse.transform((b.x0, b.y0))[0] for b in boxes)
    top = max(inverse.transform((b.x1, b.y1))[1] for b in boxes)
    dy = 4.0
    if legend:
        dy += _LEGEND_GAP
        fig.legend(
            [h for h, _ in legend],
            [label for _, label in legend],
            loc="lower left",
            bbox_to_anchor=(x0, top),
            bbox_transform=offset_copy(fig.transFigure, fig=fig, y=dy - 6, units="points"),
            ncol=len(legend),
            borderaxespad=0,
            borderpad=0,
            handlelength=1.2,
            labelcolor=INK,
        )
        dy += 14
    if subtitle:
        dy += _LINE_GAP
        fig.text(
            x0,
            top,
            subtitle,
            transform=offset_copy(fig.transFigure, fig=fig, y=dy, units="points"),
            ha="left",
            va="bottom",
            fontsize=SUBTITLE_SIZE,
            color=INK_SECONDARY,
        )
        dy += SUBTITLE_SIZE * 1.25
    dy += _LINE_GAP
    fig.text(
        x0,
        top,
        title,
        transform=offset_copy(fig.transFigure, fig=fig, y=dy, units="points"),
        ha="left",
        va="bottom",
        fontsize=TITLE_SIZE,
        fontweight="medium",
        color=INK,
    )


def dot_handle(color: str) -> Line2D:
    """A legend handle drawn as a dot."""
    return Line2D([], [], color=color, marker="o", linestyle="none", markersize=8)


def line_handle(color: str, linewidth: float = 2) -> Line2D:
    """A legend handle drawn as a short line."""
    return Line2D([], [], color=color, linewidth=linewidth)


def reference_band(
    ax: Axes, low: float, high: float, label: str | None = None, *, label_at: str = "right"
) -> None:
    """A grey horizontal band from `low` to `high`, labelled above its top edge."""
    ax.axhspan(low, high, color=BAND, linewidth=0, zorder=0)
    if label:
        _reference_label(ax, high, label, label_at)


def reference_line(
    ax: Axes, y: float, label: str | None = None, *, label_at: str = "right"
) -> None:
    """A thin grey horizontal line at `y`, labelled above it."""
    ax.axhline(y, color=REFERENCE, linewidth=0.9, zorder=1)
    if label:
        _reference_label(ax, y, label, label_at)


def _reference_label(ax: Axes, y: float, label: str, at: str) -> None:
    transform = offset_copy(
        blended_transform_factory(ax.transAxes, ax.transData), fig=ax.figure, y=4, units="points"
    )
    ax.text(
        0.995 if at == "right" else 0.005,
        y,
        label,
        transform=transform,
        ha=at,
        va="bottom",
        fontsize=10,
        color=INK_SECONDARY,
    )


def value_label(
    ax: Axes, x: float, y: float, text: str, *, side: str = "right", color: str = INK
) -> None:
    """A direct value label beside a mark, `side` "right" or "left" of it."""
    ax.annotate(
        text,
        (x, y),
        xytext=(9 if side == "right" else -9, 0),
        textcoords="offset points",
        ha="left" if side == "right" else "right",
        va="center",
        fontsize=10,
        color=color,
    )


def note(ax: Axes, x: float, y: float, text: str) -> None:
    """A grey annotation at `x` across the axes (0 to 1) and `y` in data units."""
    ax.text(
        x,
        y,
        text,
        transform=ax.get_yaxis_transform(),
        ha="left",
        va="bottom",
        fontsize=10,
        color=INK_SECONDARY,
    )


def category_ticks(
    ax: Axes,
    positions: Sequence[float],
    labels: Sequence[str],
    sublabels: Sequence[str] | None = None,
) -> None:
    """Category names on the x axis, each with an optional grey second line."""
    ax.set_xticks(list(positions), list(labels), color=INK, fontsize=10.5)
    ax.tick_params(axis="x", pad=10)
    if not sublabels:
        return
    transform = blended_transform_factory(ax.transData, ax.transAxes)
    for x, sub in zip(positions, sublabels, strict=True):
        ax.annotate(
            sub,
            (x, 0),
            xycoords=transform,
            xytext=(0, -30),
            textcoords="offset points",
            ha="center",
            va="top",
            fontsize=10,
            color=INK_TERTIARY,
            annotation_clip=False,
        )


def save(fig: Figure, path: str | Path) -> Path:
    """Write the figure as a 200 dpi PNG on white, and close it."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(path)
    plt.close(fig)
    return path
