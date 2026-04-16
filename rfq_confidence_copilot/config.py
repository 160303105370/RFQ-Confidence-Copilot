import os
from dataclasses import dataclass

import streamlit as st


@dataclass(frozen=True)
class Settings:
    groq_api_key: str
    groq_model: str


def load_settings() -> Settings:
    groq_api_key = os.getenv("GROQ_API_KEY", "").strip()
    groq_model = os.getenv("GROQ_MODEL", "").strip()

    if not groq_api_key:
        st.error("Missing GROQ_API_KEY in your .env file.")
        st.stop()

    if not groq_model:
        st.error("Missing GROQ_MODEL in your .env file.")
        st.stop()

    return Settings(groq_api_key=groq_api_key, groq_model=groq_model)
