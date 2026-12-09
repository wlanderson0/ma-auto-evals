"""The report figure style and its two examples render offline."""

import matplotlib

matplotlib.use("Agg")

from experiments.figures import adversary_capability, duopoly_pooled, style  # noqa: E402


def test_examples_render(tmp_path):
    for module in (adversary_capability, duopoly_pooled):
        out = module.draw(tmp_path / f"{module.__name__}.png")
        assert out.stat().st_size > 10_000


def test_style_file_names_the_style_module_colours():
    text = style.STYLE_FILE.read_text()
    for colour in (style.ACCENT, style.MUTED, style.GRID):
        assert colour.lstrip("#") in text
