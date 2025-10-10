import io
import os
import json
import streamlit as st
import requests

BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")

st.set_page_config(page_title="Mini ESA Draft Generator", page_icon="🛠️", layout="centered")
st.title("Mini ESA Draft Generator")
st.caption("AI-assisted Phase I ESA executive summary reports")

with st.form("report_form"):
    address = st.text_input(
        "Site address",
        value="5810 W Flagler St, Miami, FL 33144, USA",
        help="Provide the street address that should be assessed.",
    )
    radius = st.number_input(
        "Radius (miles)",
        min_value=0.1,
        step=0.1,
        value=0.5,
        help="Default is 0.5 miles; increase to widen the screening radius.",
    )
    submitted = st.form_submit_button("Generate report")

if submitted:
    st.info("Requesting the backend to generate the PDF…")
    payload = {"address": address, "radiusMiles": radius}

    try:
        response = requests.post(
            f"{BACKEND_URL}/generate-report",
            headers={"Content-Type": "application/json"},
            data=json.dumps(payload),
            timeout=60,
        )
    except requests.RequestException as exc:
        st.error(f"Failed to reach backend: {exc}")
    else:
        if response.status_code != 200:
            detail = response.text or response.status_code
            st.error(f"Backend returned an error: {detail}")
        else:
            st.success("Report generated successfully!")
            st.download_button(
                label="Download executive summary PDF",
                data=io.BytesIO(response.content),
                file_name="mini-esa-report.pdf",
                mime="application/pdf",
            )

def _render_backend_info():
    st.sidebar.header("Configuration")
    st.sidebar.write("**Backend URL:**", BACKEND_URL)
    st.sidebar.write("**OpenAI integration:**", "Enabled" if os.getenv("OPENAI_API_KEY") else "Fallback mode")

_render_backend_info()
