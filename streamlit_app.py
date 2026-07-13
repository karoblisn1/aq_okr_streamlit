import pandas as pd
import streamlit as st

from config import CSS, MEASURE_OPTIONS, PRODUCT_COLORS
from data import load_data, load_overall
import tab_okr
import tab_deepdive
import tab_table

st.set_page_config(
    page_title="Access Volumes OKR",
    layout="wide",
    initial_sidebar_state="collapsed",
)
st.html(CSS)

# ── Data ──────────────────────────────────────────────────────────────────────
with st.spinner("Loading data…"):
    df         = load_data()
    df_overall = load_overall()

measure_options = {k: v for k, v in MEASURE_OPTIONS.items() if k in df.columns}
all_months      = sorted(df["MONTH"].unique())
month_labels    = [pd.Timestamp(m).strftime("%d/%m/%Y") for m in all_months]
all_products    = sorted(df["PRODUCT_NAME"].dropna().unique().tolist())
color_map       = {p: PRODUCT_COLORS[i % len(PRODUCT_COLORS)] for i, p in enumerate(all_products)}

# ── Tabs ──────────────────────────────────────────────────────────────────────
tab1, tab2, tab3 = st.tabs(["Access Volumes OKR", "Product Deep Dive", "Table"])

with tab1:
    tab_okr.render(df, df_overall, measure_options, all_months, month_labels, all_products, color_map)

with tab2:
    tab_deepdive.render(df, measure_options, all_months, month_labels, all_products)

with tab3:
    tab_table.render(df, measure_options, all_months, month_labels)
