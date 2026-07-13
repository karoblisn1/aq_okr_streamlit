import streamlit as st
from config import LBL


def ctrl_label(text: str) -> None:
    st.html(f'<p style="{LBL}">{text}</p>')


def calc_mom(tbl) -> tuple[str, str]:
    if len(tbl) < 2:
        return "MoM N/A", "#888"
    latest, prev = tbl["Value"].iloc[-1], tbl["Value"].iloc[-2]
    pct = ((latest - prev) / abs(prev) * 100) if prev != 0 else 0
    color = "#27a769" if pct >= 0 else "#e03131"
    return f"MoM {'+'if pct >= 0 else ''}{pct:.1f}%", color


def product_filter(products: list, color_map: dict) -> list:
    ctrl_label("PRODUCT NAME")
    if "prod_open" not in st.session_state:
        st.session_state["prod_open"] = False

    n = sum(st.session_state.get(f"chk_{p}", True) for p in products)
    summary = (
        "All products"  if n == len(products) else
        "None selected" if n == 0             else
        f"{n} of {len(products)} selected"
    )

    if st.button(summary, key="prod_toggle", use_container_width=True):
        st.session_state.prod_open = not st.session_state.prod_open
        st.rerun()

    if st.session_state.prod_open:
        col_all, col_none = st.columns(2)
        with col_all:
            if st.button("Select All", key="prod_all", use_container_width=True):
                for p in products:
                    st.session_state[f"chk_{p}"] = True
                st.rerun()
        with col_none:
            if st.button("None", key="prod_none", use_container_width=True):
                for p in products:
                    st.session_state[f"chk_{p}"] = False
                st.rerun()
        sel = [p for p in products if st.checkbox(p, value=True, key=f"chk_{p}")]
    else:
        sel = [p for p in products if st.session_state.get(f"chk_{p}", True)]

    return sel if sel else list(products)


def render_legend(products: list, active: list, color_map: dict) -> None:
    ctrl_label("LEGEND")
    if "legend_expanded" not in st.session_state:
        st.session_state["legend_expanded"] = False

    shown = products if st.session_state.legend_expanded else products[:8]
    st.html("".join(
        f'<div style="display:flex;align-items:center;gap:7px;margin-bottom:5px;'
        f'font-size:11px;color:#333;font-family:inherit;opacity:{"1" if p in active else "0.3"}">'
        f'<span style="width:10px;height:10px;border-radius:2px;flex-shrink:0;'
        f'background:{color_map[p]}"></span>{p}</div>'
        for p in shown
    ))
    if len(products) > 8:
        lbl = "Show Less" if st.session_state.legend_expanded else "Show More"
        if st.button(lbl, use_container_width=True, key="legend_toggle"):
            st.session_state.legend_expanded = not st.session_state.legend_expanded
            st.rerun()
