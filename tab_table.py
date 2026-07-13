import pandas as pd
import streamlit as st
from ui import ctrl_label


def render(df, measure_options, all_months, month_labels):
    col_main, col_ctrl = st.columns([7.7, 2.3], gap="small")

    # ── Controls ──────────────────────────────────────────────────────────────
    with col_ctrl:
        with st.container(border=True):
            import datetime
            ctrl_label("DATE")
            _cy     = str(datetime.datetime.now().year)
            _start  = next((l for l in month_labels if l.endswith(f"/{_cy}")), month_labels[0])
            date_range = st.select_slider(
                "DATE (Table)", options=month_labels,
                value=(_start, month_labels[-1]),
                label_visibility="collapsed",
                key="t3_date",
            )
            ctrl_label("MEASURE VALUE")
            measure_key = st.selectbox(
                "MEASURE VALUE",
                options=list(measure_options.keys()),
                format_func=lambda k: measure_options[k],
                label_visibility="collapsed",
                key="t3_measure",
            )

    # ── Date range ────────────────────────────────────────────────────────────
    t3_start = month_labels.index(date_range[0])
    t3_end   = month_labels.index(date_range[1])
    months   = all_months[t3_start : t3_end + 1]

    # ── Pivot ─────────────────────────────────────────────────────────────────
    df_t3 = df[df["MONTH"].isin(months)].copy()
    df_t3["MonthLabel"] = df_t3["MONTH"].dt.strftime("%d/%m/%Y")
    col_order = [pd.Timestamp(m).strftime("%d/%m/%Y") for m in months]

    if measure_key == "RATIO":
        grp = (
            df_t3.dropna(subset=["ACTIVE_USERS_MAU"])
            .groupby(["PRODUCT_NAME", "MonthLabel"])
            .agg(vol=("ACCESS_VOLUMES", "sum"), mau=("ACTIVE_USERS_MAU", "sum"))
            .reset_index()
        )
        grp["Value"] = (grp["vol"] / grp["mau"].replace(0, float("nan")) * 100_000).fillna(0)
        pivot = grp.pivot(index="PRODUCT_NAME", columns="MonthLabel", values="Value")
    else:
        grp = (
            df_t3.groupby(["PRODUCT_NAME", "MonthLabel"])[measure_key]
            .sum().reset_index()
            .rename(columns={measure_key: "Value"})
        )
        pivot = grp.pivot(index="PRODUCT_NAME", columns="MonthLabel", values="Value")

    pivot = pivot.reindex(columns=[c for c in col_order if c in pivot.columns])
    pivot.index.name  = "PRODUCT_NAME"
    pivot.columns.name = None

    # ── Main area ─────────────────────────────────────────────────────────────
    with col_main:
        st.html(
            f'<div style="font-size:15px;font-weight:700;text-align:center;'
            f'color:#111;padding:6px 0 10px;font-family:inherit">'
            f'{measure_options[measure_key]}</div>'
        )
        csv_data = pivot.reset_index().to_csv(index=False).encode("utf-8")
        st.download_button(
            label="⬇ Download CSV",
            data=csv_data,
            file_name=f"access_okr_{measure_key.lower()}.csv",
            mime="text/csv",
            key="t3_download",
        )

        if pivot.empty:
            st.info("No data in the selected date range.")
            return

        fmt_str = "{:.1f}" if measure_key == "RATIO" else "{:,.0f}"

        def _blue_gradient(df):
            flat = [v for v in df.values.flatten() if pd.notna(v)]
            vmin, vmax = (min(flat), max(flat)) if flat else (0, 1)
            lo, hi = (222, 235, 247), (8, 48, 107)
            styles = pd.DataFrame("", index=df.index, columns=df.columns)
            for r in df.index:
                for c in df.columns:
                    val = df.loc[r, c]
                    if pd.isna(val) or vmax == vmin:
                        styles.loc[r, c] = "background-color: #ffffff; color: #333"
                    else:
                        t   = (val - vmin) / (vmax - vmin)
                        rgb = tuple(int(lo[i] + t * (hi[i] - lo[i])) for i in range(3))
                        txt = "white" if t > 0.55 else "#333"
                        styles.loc[r, c] = f"background-color: rgb{rgb}; color: {txt}"
            return styles

        styled = (
            pivot.style
            .apply(_blue_gradient, axis=None)
            .format(fmt_str, na_rep="")
            .set_properties(**{"font-size": "11px", "text-align": "right", "padding": "2px 8px"})
            .set_table_styles([
                {"selector": "thead th",
                 "props": [("font-size", "10px"), ("text-align", "center"),
                           ("background-color", "#f0f2f5"), ("font-weight", "600"),
                           ("padding", "3px 6px")]},
                {"selector": "tbody th",
                 "props": [("font-size", "11px"), ("text-align", "left"),
                           ("font-weight", "600"), ("min-width", "130px"),
                           ("padding", "2px 8px")]},
            ])
        )
        st.dataframe(styled, use_container_width=True, height=(len(pivot) + 1) * 36 + 4)
