from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Theme:
    primary_dark: str = "#151B2B"
    accent_yellow: str = "#F6B10A"
    background_light: str = "#FAFAF7"
    text_light: str = "#F5F7FF"
    text_dark: str = "#0F1115"
    muted: str = "#E6E7EA"
    card: str = "#1B2236"


THEME = Theme()


def page_style() -> dict:
    return {
        "backgroundColor": THEME.background_light,
        "color": THEME.text_dark,
        "padding": "16px",
        "fontFamily": "Arial, sans-serif",
    }


def card_style() -> dict:
    return {
        "backgroundColor": "white",
        "border": f"1px solid {THEME.muted}",
        "borderRadius": "8px",
        "padding": "12px",
        "marginBottom": "12px",
    }


def plot_layout_defaults() -> dict:
    return {
        "paper_bgcolor": THEME.background_light,
        "plot_bgcolor": "white",
        "font": {"color": THEME.text_dark},
        "colorway": [THEME.primary_dark, THEME.accent_yellow, "#2A9D8F", "#E76F51", "#6C5CE7"],
    }
