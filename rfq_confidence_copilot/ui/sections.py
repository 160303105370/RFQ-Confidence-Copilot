import streamlit as st


def render_sidebar(groq_model: str, catalog_rows: int) -> None:
    with st.sidebar:
        st.subheader("Settings")
        st.write(f"**Groq model:** `{groq_model}`")
        st.write(f"**Catalog rows:** {catalog_rows}")
        st.markdown("---")
        st.write("Tip: Start with a vague RFQ to show the value of human review.")


def render_decision(
    top_score: float,
    missing_fields_count: int,
    recommendation: str,
    extracted,
    top_matches,
) -> None:
    st.subheader("2) Decision")
    st.metric("Top Match Confidence", f"{top_score:.1f}/100")
    st.metric("Missing Fields", missing_fields_count)
    st.metric("Recommended Action", recommendation)

    st.markdown("**Why this was flagged:**")
    if missing_fields_count > 0:
        for field in extracted.get("missing_fields", []):
            st.write(f"- Missing: {field}")
    else:
        st.write("- No major missing fields detected")

    if not top_matches:
        return

    top_reasons = top_matches[0]["reasons"]
    if top_reasons:
        st.markdown("**Top match reasons:**")
        for reason in top_reasons:
            st.write(f"- {reason}")


def render_top_matches(top_matches) -> None:
    st.subheader("3) Top SKU Matches")

    for index, match in enumerate(top_matches, start=1):
        label = f"#{index}: {match['sku']} - {match['name']} (Score: {match['score']:.1f})"
        with st.expander(label, expanded=(index == 1)):
            st.write(f"**Category:** {match['category']}")
            st.write(f"**Material:** {match['material']}")
            st.write(f"**Size (inches):** {match['size_inches']}")
            st.write(f"**Pressure:** {match['pressure_rating']}")
            st.write(f"**Industry:** {match['industry']}")
            st.write(f"**Description:** {match['description']}")
            st.markdown("**Reasons:**")

            if match["reasons"]:
                for reason in match["reasons"]:
                    st.write(f"- {reason}")
            else:
                st.write("- General similarity match only")
