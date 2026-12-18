"""Shared scheme and plot styles. NC State values come from an NC State slide template."""
import os
from matplotlib import font_manager

# theme1.xml and theme2.xml, accent1 through accent6. slide2.xml uses red.
_series = ["#4472C4", "#ED7D31", "#A5A5A5", "#FFC000", "#5B9BD5", "#70AD47"]
_red = "#CC0000"
_font = "Avenir Next Condensed"
STYLES = {
    "skku": dict(
        step_box="#2f5597", accent="#70a251", accent2="#e08a1e",
        box_grey="#f2f2f2", arrow="#333333", text="#333333", white="white",
        team_colors=["#3f6fb5", "#7b5ea7", "#70a251", "#e08a1e"],
        cmap="Blues", font_family="Arial",
        palette=["#77AEB3", "#E5885D", "#C7C4B5", "#A1C2DE", "#B4944B"],
        model="#3b6fb6", row_text="#1c1c1c", dimension="#555555",
        generators=["#27324f", "#8e78b8", "#4f9c86", "#a67c52", "#1f6b6b", "#c7659a", "#6b6b6b"],
        row_header="#7a879c", highlight="#b3261e",
    ),
    "ncsu": dict(
        step_box=_red, accent=_red, accent2=_series[0],
        box_grey="#f2f2f2", arrow="#535353", text="#000000", white="#FFFFFF",
        team_colors=[_red, _series[0], _series[1], _series[5]],
        cmap="Reds", font_family=_font if _font in font_manager.get_font_names() else "Arial",
        palette=_series, model=_red, row_text="#000000", dimension="#535353",
        generators=[_red, *_series], row_header="#535353", highlight=_red,
    ),
}


def get_style(name=None):
    key = (name or os.getenv("FIG_STYLE") or "skku").strip().lower()
    key = {"nc state": "ncsu", "mrs": "ncsu"}.get(key, key)
    if key not in STYLES:
        raise ValueError(f"Unknown FIG_STYLE {key!r}. Choose skku or ncsu.")
    return dict(STYLES[key], name=key)
