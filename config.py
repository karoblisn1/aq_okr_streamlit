MEASURE_OPTIONS = {
    "ACCESS_VOLUMES":               "Access Volumes",
    "ACCESS_VOLUMES_REDISTRIBUTED": "Access Volumes Redistributed",
    "ACTIVE_USERS_MAU":             "Active Users (MAU)",
    "RATIO":                        "Access Queries per 100k MAU",
}

ALLOWED_PRODUCTS = {
    "ClinicalKey (CK)", "ClinicalKey AI", "Complete Anatomy",
    "eBooks+", "Evolve", "HESI", "LeapSpace", "Mendeley",
    "Osmosis", "ScienceDirect", "Scopus", "SIM/Skills",
}

# Products that show the ACCESS_VOLUMES line on the deep dive chart
DUAL_LINE_PRODUCTS = {"ClinicalKey (CK)", "Mendeley", "ScienceDirect", "Scopus"}

PRODUCT_COLORS = [
    "#f5c518", "#8ecae6", "#26c6aa", "#1565c0", "#283593",
    "#f4a261", "#90caf9", "#66bb6a", "#ef5350", "#ce93d8",
    "#a5d6a7", "#ff8a65", "#4db6ac", "#aed581", "#ffb74d",
]

CSS = """
<style>
[data-testid="stHeader"]             { display: none !important; }
[data-testid="stMainBlockContainer"] { padding: 1rem 1.5rem !important; }
[data-testid="stAppViewContainer"],
section[data-testid="stMain"]        { background: #ffffff !important; }
div[data-testid="stVerticalBlockBorderWrapper"] > div {
    border: 1px solid #dde1e7 !important; border-radius: 6px !important; padding: 0 !important;
}
[data-testid="stVerticalBlock"] { gap: 0.5rem !important; }
[data-testid="stSelectbox"] > div > div {
    min-height: 36px !important; border: 1px solid #dde1e7 !important;
    border-radius: 4px !important; background: #ffffff !important;
}
[data-testid="stSelectbox"], [data-testid="stSelectbox"] * {
    cursor: pointer !important; caret-color: transparent !important;
}
[data-testid="stSelectbox"] svg { width: 16px !important; height: 16px !important; }
[data-baseweb="single-value"],
[data-testid="stVerticalBlockBorderWrapper"] [data-testid="stButton"] > button p,
[data-testid="stVerticalBlockBorderWrapper"] [data-testid="stButton"] > button {
    font-size: 14px !important; font-weight: 400 !important;
    color: #31333f !important; font-family: inherit !important;
}
[data-testid="stVerticalBlockBorderWrapper"] [data-testid="stButton"] > button {
    min-height: 36px !important; border: 1px solid #dde1e7 !important;
    border-radius: 4px !important; background: #ffffff !important;
    box-shadow: none !important; width: 100% !important;
    display: flex !important; align-items: center !important;
    justify-content: flex-start !important; padding: 0 10px !important;
}
[data-testid="stVerticalBlockBorderWrapper"] [data-testid="stButton"] > button p {
    text-align: left !important; margin: 0 !important; width: 100% !important;
    display: flex !important; justify-content: space-between !important;
}
[data-testid="stVerticalBlockBorderWrapper"] [data-testid="stButton"] > button p::after {
    content: "›" !important; color: #666 !important; font-size: 18px !important; line-height: 1 !important;
}
[data-testid="stVerticalBlockBorderWrapper"] [data-testid="stButton"] > button:hover {
    border-color: #9ca3af !important; background: #f9fafb !important;
}
[data-testid="stCheckbox"] { margin-bottom: 0 !important; padding: 1px 0 !important; }
[data-testid="stCheckbox"] label {
    font-size: 12px !important; font-weight: 400 !important; text-transform: none !important;
    letter-spacing: normal !important; color: #333 !important; gap: 6px !important; cursor: pointer !important;
}
[data-testid="stSlider"] { padding-bottom: 0 !important; margin-bottom: 0 !important; }
[data-testid="stSlider"] [data-testid="stTickBarMin"],
[data-testid="stSlider"] [data-testid="stTickBarMax"],
[data-testid="stSlider"] div[class*="tickBar"] { display: none !important; }
iframe { margin: 0 !important; }
[data-testid="stTabs"] [data-testid="stTab"] { font-size: 13px !important; font-weight: 500 !important; }
</style>
"""

# Shared Altair axis style
AX = dict(
    labelFontSize=10, titleOpacity=0, gridColor="#f0f0f0",
    domainColor="#dde1e7", tickColor="#dde1e7", labelColor="#666",
)

# Inline label style
LBL = (
    "font-size:10px;font-weight:700;letter-spacing:.07em;"
    "text-transform:uppercase;color:#111;"
    "margin:8px 0 4px 0;line-height:1.4;font-family:inherit;display:block"
)
