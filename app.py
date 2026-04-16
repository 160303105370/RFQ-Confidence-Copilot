import json

import streamlit as st
from dotenv import load_dotenv

from rfq_confidence_copilot.config import load_settings
from rfq_confidence_copilot.data.catalog import load_catalog
from rfq_confidence_copilot.matching.scoring import confidence_label, score_catalog_match
from rfq_confidence_copilot.messaging.followup import make_followup_message
from rfq_confidence_copilot.services.extraction import RfqExtractor
from rfq_confidence_copilot.ui.sections import (
    render_decision,
    render_sidebar,
    render_top_matches,
)


SAMPLE_EMAIL = """Hi team,

Need 6 high-pressure stainless valves, 2-inch, similar to Apollo series, for food processing.
Please send quote today if possible.

Thanks,
Mark
"""


def rank_catalog_matches(extracted, catalog_df):
    scored_results = []

    for _, row in catalog_df.iterrows():
        score, reasons = score_catalog_match(extracted, row)
        scored_results.append(
            {
                "sku": row["sku"],
                "name": row["name"],
                "category": row["category"],
                "material": row["material"],
                "size_inches": row["size_inches"],
                "pressure_rating": row["pressure_rating"],
                "industry": row["industry"],
                "description": row["description"],
                "score": score,
                "reasons": reasons,
            }
        )

    return sorted(scored_results, key=lambda item: item["score"], reverse=True)


def main():
    st.set_page_config(
        page_title="RFQ Confidence Copilot",
        page_icon=":incoming_envelope:",
        layout="wide",
    )

    load_dotenv()
    settings = load_settings()
    extractor = RfqExtractor(settings.groq_api_key, settings.groq_model)
    catalog_df = load_catalog()

    st.title(":incoming_envelope: RFQ Confidence Copilot")
    st.caption(
        "Paste an industrial RFQ email, extract key specs, rank likely SKUs, "
        "and flag ambiguity before quoting."
    )

    render_sidebar(settings.groq_model, len(catalog_df))

    email_text = st.text_area("Paste RFQ email", value=SAMPLE_EMAIL, height=220)

    if not st.button("Analyze RFQ", type="primary"):
        return

    if not email_text.strip():
        st.warning("Please paste an RFQ email first.")
        st.stop()

    try:
        with st.spinner("Extracting RFQ details with Groq..."):
            extracted = extractor.extract(email_text)

        st.success("RFQ parsed successfully.")

        ranked = rank_catalog_matches(extracted, catalog_df)
        top_matches = ranked[:3]
        top_score = top_matches[0]["score"] if top_matches else 0
        missing_fields_count = len(extracted.get("missing_fields", []))
        recommendation = confidence_label(top_score, missing_fields_count)

        col1, col2 = st.columns([1, 1])

        with col1:
            st.subheader("1) Extracted Request")
            st.json(extracted)

        with col2:
            render_decision(
                top_score=top_score,
                missing_fields_count=missing_fields_count,
                recommendation=recommendation,
                extracted=extracted,
                top_matches=top_matches,
            )

        render_top_matches(top_matches)

        st.subheader("4) Suggested Follow-up to Customer")
        st.code(make_followup_message(extracted), language="text")

        st.subheader("5) Short Business Summary")
        st.info(
            "This helps Avent-like workflows because it does not just guess the SKU. "
            "It shows uncertainty, explains the likely match, and catches missing specs "
            "before a bad quote or order goes downstream."
        )

    except json.JSONDecodeError:
        st.error(
            "The model response was not valid JSON. Try again, or switch to a more "
            "reliable instruction-following model in GROQ_MODEL."
        )
    except Exception as error:
        st.error(f"Something went wrong: {error}")


if __name__ == "__main__":
    main()
