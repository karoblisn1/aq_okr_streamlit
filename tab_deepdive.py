import datetime
import pandas as pd
import streamlit as st
import altair as alt
from config import AX, DUAL_LINE_PRODUCTS
from ui import ctrl_label


def render(df, measure_options, all_months, month_labels, all_products):
    col_charts, col_ctrl = st.columns([7.7, 2.3], gap="small")

    # ── Controls ──────────────────────────────────────────────────────────────
    with col_ctrl:
        with st.container(border=True):
            ctrl_label("DATE")
            _cy2    = str(datetime.datetime.now().year)
            _start2 = next((l for l in month_labels if l.endswith(f"/{_cy2}")), month_labels[0])
            date_range = st.select_slider(
                "DATE (Sheet 2)", options=month_labels,
                value=(_start2, month_labels[-1]),
                label_visibility="collapsed",
                key="s2_date",
            )
            ctrl_label("PRODUCT NAME")
            selected_product = st.selectbox(
                "PRODUCT NAME", options=all_products,
                label_visibility="collapsed",
                key="s2_product",
            )
            ctrl_label("MEASURE NAMES")
            _legend = [
                ("#26c6aa", "ACCESS_VOLUMES_REDISTRIBUTED"),
                ("#1565c0", "ACCESS_VOLUMES"),
                ("#bdbdbd", "ACTIVE_USERS_MAU"),
            ]
            st.html("".join(
                f'<div style="display:flex;align-items:center;gap:7px;margin-bottom:6px;'
                f'font-size:11px;color:#333;font-family:inherit;'
                f'opacity:{"0.35" if (lbl == "ACCESS_VOLUMES" and selected_product not in DUAL_LINE_PRODUCTS) else "1"}">'
                f'<span style="width:22px;height:3px;border-radius:2px;flex-shrink:0;background:{color}"></span>'
                f'{"<b>" if lbl != "ACTIVE_USERS_MAU" else ""}{lbl}{"</b>" if lbl != "ACTIVE_USERS_MAU" else ""}'
                f'</div>'
                for color, lbl in _legend
            ))

    # ── Date range ────────────────────────────────────────────────────────────
    s2_start = month_labels.index(date_range[0])
    s2_end   = month_labels.index(date_range[1])
    months   = all_months[s2_start : s2_end + 1]

    # ── KPI data (unfiltered by date — always show latest month) ──────────────
    df_prod_all = (
        df[df["PRODUCT_NAME"] == selected_product]
        .groupby("MONTH")
        .agg(
            ACCESS_VOLUMES_REDISTRIBUTED=("ACCESS_VOLUMES_REDISTRIBUTED", "sum"),
            ACTIVE_USERS_MAU=("ACTIVE_USERS_MAU", "sum"),
            ACCESS_VOLUMES=("ACCESS_VOLUMES", "sum"),
        )
        .reset_index()
        .sort_values("MONTH")
    )

    with col_charts:
        if df_prod_all.empty:
            st.warning(f"No data available for {selected_product}.")
            return

        latest     = df_prod_all.iloc[-1]
        month_lbl  = pd.Timestamp(latest["MONTH"]).strftime("%m.%y")
        redist_val = latest["ACCESS_VOLUMES_REDISTRIBUTED"]
        mau_val    = latest["ACTIVE_USERS_MAU"]
        ratio_val  = (
            latest["ACCESS_VOLUMES"] / latest["ACTIVE_USERS_MAU"] * 100_000
            if latest["ACTIVE_USERS_MAU"] > 0 else 0.0
        )

        # ── KPI boxes ─────────────────────────────────────────────────────────
        _kbox = "background:#283593;border-radius:6px;padding:14px 18px;color:white;font-family:inherit"
        _khdr = "font-size:12px;font-weight:600;letter-spacing:.02em;margin-bottom:10px;line-height:1.4;opacity:0.9"
        _kval = "font-size:30px;font-weight:700;line-height:1;letter-spacing:-.5px"

        kpi_a, kpi_b, kpi_c = st.columns(3)
        with kpi_a:
            st.html(f'<div style="{_kbox}"><div style="{_khdr}">{month_lbl} | Redistributed Access Queries</div><div style="{_kval}">{redist_val:,.0f}</div></div>')
        with kpi_b:
            st.html(f'<div style="{_kbox}"><div style="{_khdr}">{month_lbl} | Monthly Active Users</div><div style="{_kval}">{mau_val:,.0f}</div></div>')
        with kpi_c:
            st.html(f'<div style="{_kbox}"><div style="{_khdr}">{month_lbl} | Access Queries / 100k MAU</div><div style="{_kval}">{ratio_val:,.1f}</div></div>')

        # ── Chart data (date-filtered) ─────────────────────────────────────────
        df_grp = (
            df[
                (df["PRODUCT_NAME"] == selected_product) &
                (df["MONTH"].isin(months))
            ]
            .groupby("MONTH")
            .agg(
                ACTIVE_USERS_MAU=("ACTIVE_USERS_MAU", "sum"),
                ACCESS_VOLUMES_REDISTRIBUTED=("ACCESS_VOLUMES_REDISTRIBUTED", "sum"),
                ACCESS_VOLUMES=("ACCESS_VOLUMES", "sum"),
            )
            .reset_index()
            .sort_values("MONTH")
        )
        df_grp["Label"] = df_grp["MONTH"].dt.strftime("%B %Y")
        df_grp["RATIO"] = (
            df_grp["ACCESS_VOLUMES"] /
            df_grp["ACTIVE_USERS_MAU"].replace(0, float("nan")) * 100_000
        ).fillna(0)
        label_order = df_grp["Label"].tolist()

        # ── Middle chart: bars (MAU) + lines (volumes) ─────────────────────────
        with st.container(border=True):
            st.html(
                f'<div style="font-size:13px;font-weight:600;text-align:center;'
                f'color:#111;padding:10px 0 2px;font-family:inherit">'
                f'Access Volumes and Active Users | {selected_product}</div>'
            )
            if df_grp.empty:
                st.info("No data in the selected date range.")
            else:
                line_cols = ["ACCESS_VOLUMES_REDISTRIBUTED"]
                if selected_product in DUAL_LINE_PRODUCTS:
                    line_cols.append("ACCESS_VOLUMES")

                df_lines = df_grp.melt(
                    id_vars=["MONTH", "Label"],
                    value_vars=line_cols,
                    var_name="Metric",
                    value_name="LineValue",
                )
                line_colors = {"ACCESS_VOLUMES_REDISTRIBUTED": "#26c6aa", "ACCESS_VOLUMES": "#1565c0"}
                line_scale  = alt.Scale(domain=line_cols, range=[line_colors[c] for c in line_cols])

                bars = (
                    alt.Chart(df_grp).mark_bar(
                        color="#bdbdbd", opacity=0.85,
                        cornerRadiusTopLeft=2, cornerRadiusTopRight=2,
                    )
                    .encode(
                        x=alt.X("Label:N", sort=label_order, title=None, axis=alt.Axis(**AX, labelAngle=-35)),
                        y=alt.Y("ACTIVE_USERS_MAU:Q", title="ACTIVE USERS", axis=alt.Axis(**AX, format="~s")),
                        tooltip=[
                            alt.Tooltip("Label:N", title="Month"),
                            alt.Tooltip("ACTIVE_USERS_MAU:Q", title="Active Users MAU", format=",.0f"),
                        ],
                    )
                )
                lines = (
                    alt.Chart(df_lines).mark_line(strokeWidth=2.5, point=False)
                    .encode(
                        x=alt.X("Label:N", sort=label_order),
                        y=alt.Y("LineValue:Q", title="ACCESS VOLUMES", axis=alt.Axis(**AX, format="~s", orient="right")),
                        color=alt.Color("Metric:N", scale=line_scale, legend=None),
                        tooltip=[
                            alt.Tooltip("Label:N", title="Month"),
                            alt.Tooltip("Metric:N", title="Measure"),
                            alt.Tooltip("LineValue:Q", title="Value", format=",.0f"),
                        ],
                    )
                )
                mid_chart = (
                    alt.layer(bars, lines)
                    .resolve_scale(y="independent")
                    .properties(height=290, background="transparent")
                    .configure_view(strokeWidth=0)
                )
                st.altair_chart(mid_chart, use_container_width=True)

        # ── Bottom chart: ratio bars ───────────────────────────────────────────
        with st.container(border=True):
            st.html(
                f'<div style="font-size:13px;font-weight:600;text-align:center;'
                f'color:#111;padding:10px 0 2px;font-family:inherit">'
                f'Access Queries per 100k MAU | {selected_product}</div>'
            )
            if df_grp.empty:
                st.info("No data in the selected date range.")
            else:
                bot_bars = (
                    alt.Chart(df_grp).mark_bar(
                        color="#f4a261", cornerRadiusTopLeft=2, cornerRadiusTopRight=2,
                    )
                    .encode(
                        x=alt.X("Label:N", sort=label_order, title=None, axis=alt.Axis(**AX, labelAngle=-35)),
                        y=alt.Y("RATIO:Q", title=None, axis=alt.Axis(**AX, format=".1f")),
                        tooltip=[
                            alt.Tooltip("Label:N", title="Month"),
                            alt.Tooltip("RATIO:Q", title="Queries per 100k MAU", format=",.1f"),
                        ],
                    )
                )
                bot_text = (
                    alt.Chart(df_grp).mark_text(dy=-6, fontSize=10, fontWeight=600, color="#444")
                    .encode(
                        x=alt.X("Label:N", sort=label_order),
                        y=alt.Y("RATIO:Q"),
                        text=alt.Text("RATIO:Q", format=".1f"),
                    )
                )
                bot_chart = (
                    (bot_bars + bot_text)
                    .properties(height=230, background="transparent")
                    .configure_view(strokeWidth=0)
                )
                st.altair_chart(bot_chart, use_container_width=True)
