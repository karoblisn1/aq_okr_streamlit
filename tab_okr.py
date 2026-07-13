import datetime
import pandas as pd
import streamlit as st
import altair as alt
from config import AX
from ui import ctrl_label, calc_mom, product_filter, render_legend


def render(df, df_overall, measure_options, all_months, month_labels, all_products, color_map):
    col_kpi, col_charts, col_ctrl = st.columns([1.3, 5.6, 2.1], gap="small")

    # ── Controls ──────────────────────────────────────────────────────────────
    with col_ctrl:
        with st.container(border=True):
            ctrl_label("DATE")
            _cy    = str(datetime.datetime.now().year)
            _start = next((l for l in month_labels if l.endswith(f"/{_cy}")), month_labels[0])
            date_range = st.select_slider(
                "DATE", options=month_labels,
                value=(_start, month_labels[-1]),
                label_visibility="collapsed",
            )
            ctrl_label("MEASURE VALUE")
            measure_key = st.selectbox(
                "MEASURE VALUE", options=list(measure_options.keys()),
                format_func=lambda k: measure_options[k],
                label_visibility="collapsed",
            )
            active_products = product_filter(all_products, color_map)
            render_legend(all_products, active_products, color_map)

    # ── Derived state ─────────────────────────────────────────────────────────
    start_idx       = month_labels.index(date_range[0])
    end_idx         = month_labels.index(date_range[1])
    months_in_range = all_months[start_idx : end_idx + 1]
    measure_label   = measure_options[measure_key]

    kpi_value = float(df_overall["YTD_RATIO"].dropna().iloc[-1])

    ov = df_overall[df_overall["MONTH"].isin(months_in_range)].sort_values("MONTH").copy()
    ov["Label"] = ov["MONTH"].dt.strftime("%b %Y")
    bottom_data = ov[["MONTH", "MONTHLY_RATIO", "Label"]].rename(
        columns={"MONTH": "Month", "MONTHLY_RATIO": "Value"}
    )
    mom_str, mom_color = calc_mom(bottom_data)

    mask = df["MONTH"].isin(months_in_range)
    if len(active_products) < len(all_products):
        mask &= df["PRODUCT_NAME"].isin(active_products)
    filtered = df[mask].copy()

    prods       = [p for p in all_products if p in active_products][:15]
    month_order = ov["Label"].tolist()
    color_scale = alt.Scale(domain=prods, range=[color_map[p] for p in prods])

    # ── Top chart ─────────────────────────────────────────────────────────────
    if measure_key == "RATIO":
        grp = (
            filtered.dropna(subset=["ACTIVE_USERS_MAU"])
            .loc[lambda d: d["PRODUCT_NAME"].isin(prods)]
            .groupby(["MONTH", "PRODUCT_NAME"])
            .agg(vol=("ACCESS_VOLUMES", "sum"), mau=("ACTIVE_USERS_MAU", "sum"))
            .reset_index()
        )
        grp["RATIO"] = (grp["vol"] / grp["mau"].replace(0, float("nan")) * 100_000).fillna(0)
        grp["Label"] = grp["MONTH"].dt.strftime("%b %Y")
        totals_df    = grp.groupby("Label")["RATIO"].sum().reset_index()
        totals_df.columns = ["Label", "Total"]

        top_bars = (
            alt.Chart(grp).mark_bar()
            .encode(
                x=alt.X("Label:N", sort=month_order, title=None, axis=alt.Axis(**AX, labelAngle=-35)),
                y=alt.Y("RATIO:Q", title=None, axis=alt.Axis(**AX, format=".1f")),
                color=alt.Color("PRODUCT_NAME:N", legend=None, scale=color_scale),
                tooltip=[
                    alt.Tooltip("Label:N", title="Month"),
                    alt.Tooltip("PRODUCT_NAME:N", title="Product"),
                    alt.Tooltip("RATIO:Q", title=measure_label, format=",.1f"),
                ],
            )
        )
        top_text = (
            alt.Chart(totals_df).mark_text(dy=-6, fontSize=10, fontWeight=600, color="#444")
            .encode(
                x=alt.X("Label:N", sort=month_order),
                y=alt.Y("Total:Q"),
                text=alt.Text("Total:Q", format=".1f"),
            )
        )
    else:
        prod_df = (
            filtered[filtered["PRODUCT_NAME"].isin(prods)]
            .groupby(["MONTH", "PRODUCT_NAME"])[measure_key].sum().reset_index()
        )
        prod_df["Label"] = prod_df["MONTH"].dt.strftime("%b %Y")
        totals_df        = prod_df.groupby("Label")[measure_key].sum().reset_index()
        totals_df.columns = ["Label", "Total"]

        top_bars = (
            alt.Chart(prod_df).mark_bar()
            .encode(
                x=alt.X("Label:N", sort=month_order, title=None, axis=alt.Axis(**AX, labelAngle=-35)),
                y=alt.Y(f"{measure_key}:Q", title=None, axis=alt.Axis(**AX, format="~s")),
                color=alt.Color("PRODUCT_NAME:N", legend=None, scale=color_scale),
                tooltip=[
                    alt.Tooltip("Label:N", title="Month"),
                    alt.Tooltip("PRODUCT_NAME:N", title="Product"),
                    alt.Tooltip(f"{measure_key}:Q", title=measure_label, format=",.0f"),
                ],
            )
        )
        top_text = (
            alt.Chart(totals_df).mark_text(dy=-6, fontSize=10, fontWeight=600, color="#444")
            .encode(
                x=alt.X("Label:N", sort=month_order),
                y=alt.Y("Total:Q"),
                text=alt.Text("Total:Q", format="~s"),
            )
        )

    top_chart = (
        (top_bars + top_text if len(prods) == 1 else top_bars)
        .properties(height=290, background="transparent")
        .configure_view(strokeWidth=0)
    )

    # ── Bottom chart ──────────────────────────────────────────────────────────
    bottom_bars = (
        alt.Chart(bottom_data)
        .mark_bar(color="#1565c0", cornerRadiusTopLeft=2, cornerRadiusTopRight=2)
        .encode(
            x=alt.X("Label:N", sort=None, title=None, axis=alt.Axis(**AX, labelAngle=-35)),
            y=alt.Y("Value:Q", title=None, axis=alt.Axis(**AX, format=".1f")),
            tooltip=[
                alt.Tooltip("Label:N", title="Month"),
                alt.Tooltip("Value:Q", title="Access Queries per 100k MAU", format=",.1f"),
            ],
        )
    )
    bottom_text = (
        alt.Chart(bottom_data).mark_text(dy=-6, fontSize=10, fontWeight=600, color="#444")
        .encode(
            x=alt.X("Label:N", sort=None),
            y=alt.Y("Value:Q"),
            text=alt.Text("Value:Q", format=".1f"),
        )
    )
    bottom_chart = (
        (bottom_bars + bottom_text)
        .properties(height=230, background="transparent")
        .configure_view(strokeWidth=0)
    )

    # ── Render ────────────────────────────────────────────────────────────────
    with col_kpi:
        with st.container(border=True):
            st.html(f"""
            <div style="padding:14px 16px;font-family:inherit">
                <div style="font-size:11px;font-weight:600;color:#444;line-height:1.4;margin-bottom:8px">
                    YTD Ratio Across Products
                </div>
                <div style="font-size:30px;font-weight:700;color:#111;line-height:1">{kpi_value:.1f}</div>
                <div style="font-size:13px;font-weight:600;margin-top:8px;color:{mom_color}">{mom_str}</div>
            </div>
            """)

    with col_charts:
        with st.container(border=True):
            st.html(f'<div style="font-size:13px;font-weight:600;text-align:center;color:#111;padding:10px 0 2px;font-family:inherit">{measure_label} by Product</div>')
            st.altair_chart(top_chart, use_container_width=True)

        with st.container(border=True):
            st.html('<div style="font-size:13px;font-weight:600;text-align:center;color:#111;padding:10px 0 2px;font-family:inherit">Access Queries per 100k MAU Across Products</div>')
            st.altair_chart(bottom_chart, use_container_width=True)
