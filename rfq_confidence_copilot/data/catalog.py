from pathlib import Path

import pandas as pd
import streamlit as st


def load_catalog(path: str = "catalog.csv") -> pd.DataFrame:
    catalog_path = Path(path)

    if not catalog_path.exists():
        st.error(f"Could not find {catalog_path}. Please create it in the project folder.")
        st.stop()

    return pd.read_csv(catalog_path).fillna("")
