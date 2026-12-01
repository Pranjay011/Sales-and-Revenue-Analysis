"""Theme helpers: palette lookup, colour utilities and CSS injection."""
import colorsys
from functools import lru_cache

import streamlit as st

from .config import CSS_FILE, DEFAULT_THEME, THEMES


def palette() -> dict:
    """Return the palette of the theme currently selected in the sidebar.

    Streamlit reruns the script on every interaction, so the palette must be
    looked up at call time (not stored in a module-level constant).
    """
    if st.session_state.get("theme") not in THEMES:
        st.session_state["theme"] = DEFAULT_THEME
    return THEMES[st.session_state["theme"]]


def colors():
    """Return (PAL, ACCENT, ACCENT2, ACCENT3) for the active theme."""
    pal = palette()
    return pal, pal["cw"][0], pal["cw"][1], pal["cw"][2]


def hex_to_rgb(color: str) -> tuple:
    color = color.lstrip("#")
    return tuple(int(color[i:i + 2], 16) for i in (0, 2, 4))


def rgba(color: str, alpha: float) -> str:
    r, g, b = hex_to_rgb(color)
    return f"rgba({r},{g},{b},{alpha})"


def theme_variables_css() -> str:
    """CSS variables generated from the selected theme."""
    PAL, ACCENT, ACCENT2, ACCENT3 = colors()
    ar, ag, ab = hex_to_rgb(ACCENT)
    br, bg_, bb = hex_to_rgb(ACCENT2)
    r, g, b = [v / 255 for v in hex_to_rgb(ACCENT)]
    hue = round(colorsys.rgb_to_hsv(r, g, b)[0] * 360)
    return (
        ":root{--bg:%s;--sf:%s;--sf2:%s;--bd:%s;--tx:%s;--mu:%s;--a:%s;--b:%s;--c:%s;"
        "--a-rgb:%d,%d,%d;--b-rgb:%d,%d,%d;--hue:%ddeg}"
        % (PAL["bg"], PAL["sf"], PAL["sf2"], PAL["bd"], PAL["tx"], PAL["mu"],
           ACCENT, ACCENT2, ACCENT3, ar, ag, ab, br, bg_, bb, hue)
    )


@lru_cache(maxsize=1)
def _static_css() -> str:
    return CSS_FILE.read_text(encoding="utf-8")


def inject_styles() -> None:
    """Inject the theme variables and the static stylesheet into the page."""
    st.markdown(f"<style>{theme_variables_css()}{_static_css()}</style>", unsafe_allow_html=True)
