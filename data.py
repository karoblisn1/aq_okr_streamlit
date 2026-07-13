import pandas as pd
import streamlit as st
from snowflake.snowpark.context import get_active_session
from config import ALLOWED_PRODUCTS

session = get_active_session()


@st.cache_data(ttl=1_814_400)
def load_data() -> pd.DataFrame:
    df = session.sql(
        "SELECT * FROM ELS_RP_WS_PROD.IDENTITY_ANALYTICS.ACCESS_USAGE_OKR"
    ).to_pandas()
    df.columns = [c.upper() for c in df.columns]
    df["MONTH"] = pd.to_datetime(df["MONTH"])
    return df[df["PRODUCT_NAME"].isin(ALLOWED_PRODUCTS)]


@st.cache_data(ttl=1_814_400)
def load_overall() -> pd.DataFrame:
    df = session.sql(
        "SELECT * FROM ELS_RP_WS_PROD.IDENTITY_ANALYTICS.ACCESS_USAGE_OKR_OVERALL"
    ).to_pandas()
    df.columns = [c.upper() for c in df.columns]
    df["MONTH"] = pd.to_datetime(df["MONTH"])
    return df.sort_values("MONTH").reset_index(drop=True)
