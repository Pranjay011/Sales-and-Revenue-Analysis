"""Static configuration: themes, fonts and file locations."""
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DATASET = PROJECT_ROOT / "data" / "sample_sales_data.csv"
CSS_FILE = Path(__file__).resolve().parent / "assets" / "style.css"

FONT_BODY = "Plus Jakarta Sans, sans-serif"
FONT_HEAD = "Space Grotesk, sans-serif"

# Every theme is dark. "cw" is the chart colour sequence (first three = accents).
THEMES = {
    "🟣 Midnight": dict(bg="#0A0C16", sf="#10142A", sf2="#171C38", bd="#262C52", tx="#EEF0FA", mu="#9AA1C3",
                        cw=["#7C83FF", "#FF7AC6", "#5EEAD4", "#FBBF24", "#60A5FA", "#C4B5FD"]),
    "🔵 Ocean": dict(bg="#05131A", sf="#0A1F29", sf2="#102B38", bd="#1B4152", tx="#E8F6FA", mu="#8FB3C0",
                     cw=["#22D3EE", "#38BDF8", "#A7F3D0", "#818CF8", "#FDE68A", "#F0ABFC"]),
    "🟠 Ember": dict(bg="#140B09", sf="#1E1311", sf2="#2A1B17", bd="#4A2E26", tx="#FBEFEA", mu="#C2A196",
                     cw=["#FF8A4C", "#FFC857", "#FF5C7A", "#F59E0B", "#FB7185", "#FDBA74"]),
    "🟢 Forest": dict(bg="#07120D", sf="#0E1E16", sf2="#152B20", bd="#234A37", tx="#E9F7EF", mu="#8FB8A2",
                      cw=["#34D399", "#A3E635", "#FDE68A", "#2DD4BF", "#86EFAC", "#FCA5A5"]),
    "🌸 Orchid": dict(bg="#110919", sf="#1A1027", sf2="#251637", bd="#432A63", tx="#F6EEFB", mu="#B7A0CE",
                      cw=["#C084FC", "#F472B6", "#60A5FA", "#A78BFA", "#FB7185", "#67E8F9"]),
}
DEFAULT_THEME = "🟣 Midnight"
