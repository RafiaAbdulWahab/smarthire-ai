import streamlit as st
import requests, base64
import fitz  # PyMuPDF
import pandas as pd

API_URL = "http://127.0.0.1:8000"

st.set_page_config(page_title="SmartHire AI - Agentic Recruitment", layout="wide")
st.title("SmartHire AI: Agentic Recruitment & Governance Pipeline")

def extract_text_from_pdf(file):
    doc = fitz.open(stream=file.read(), filetype="pdf")
    return "".join([page.get_text() for page in doc])

# --- SIDEBAR: UPLOAD & PROCESS ---
st.sidebar.header("Upload Resumes")
uploaded_files = st.sidebar.file_uploader(
    "Upload PDF or Image",
    type=["pdf", "png", "jpg", "jpeg"],
    accept_multiple_files=True
)
job_desc = st.sidebar.text_area("Target Job Description", placeholder="Enter job description here...")

if st.sidebar.button("Start AI Analysis", type="primary"):
    if not uploaded_files or not job_desc.strip():
        st.sidebar.error("Both Job Description and at least one Resume file are required.")
    else:
        for file in uploaded_files:
            with st.spinner(f"Analyzing {file.name}..."):
                if file.type == "application/pdf":
                    content = extract_text_from_pdf(file)
                else:
                    base64_image = base64.b64encode(file.getvalue()).decode("utf-8")
                    content = f"data:{file.type};base64,{base64_image}"

                payload = {"job_description": job_desc, "resume_text": content}

                try:
                    res = requests.post(f"{API_URL}/analyze-resume", json=payload, timeout=60)
                    if res.status_code == 200:
                        st.sidebar.success(f"{file.name} processed successfully.")
                    else:
                        try:
                            err = res.json().get("detail", "Unknown server error")
                        except Exception:
                            err = res.text
                        st.sidebar.error(f"{file.name} failed: {err}")
                except Exception as e:
                    st.sidebar.error(f"Connection error: {e}")

        st.info("Analysis complete. Click 'Refresh Data' to view updated records.")

# --- SIDEBAR: DELETE RECORD ---
st.sidebar.markdown("---")
st.sidebar.subheader("Delete Record")
del_id = st.sidebar.number_input("Candidate ID", min_value=1, step=1)
if st.sidebar.button("Delete Record"):
    try:
        requests.delete(f"{API_URL}/candidates/{del_id}", timeout=10)
        st.sidebar.success(f"Candidate ID {del_id} deleted.")
        st.rerun()
    except Exception as e:
        st.sidebar.error(f"Failed to delete record: {e}")

# --- MAIN AREA: SYSTEM OF RECORD ---
st.subheader("Candidate System of Record")
if st.button("Refresh Data"):
    st.rerun()

try:
    resp = requests.get(f"{API_URL}/candidates", timeout=10).json()
    data = resp.get("candidates", [])

    if data:
        df = pd.DataFrame(data)
        display_cols = [
            col for col in ["id", "candidate_name", "candidate_email", "score", "email_status", "reasoning"]
            if col in df.columns
        ]
        st.dataframe(df[display_cols], use_container_width=True, hide_index=True)

        # --- HUMAN-IN-THE-LOOP APPROVAL LAYER ---
        st.markdown("---")
        st.subheader("Human-in-the-Loop: Email Draft Approval")

        pending = [c for c in data if c.get("email_status") == "Pending Approval"]

        if pending:
            for cand in pending:
                action_label = "Interview Invite" if cand.get("score", 0) >= 70 else "Rejection Notice"
                with st.expander(
                    f"ID {cand['id']} | {cand.get('candidate_name', 'Unknown')} | Score: {cand.get('score', 0)} | Proposed: {action_label}",
                    expanded=True
                ):
                    st.write(f"**Recipient Email:** {cand.get('candidate_email') or 'N/A'}")
                    st.text_area(
                        "AI-Generated Email Draft",
                        value=cand.get("email_draft") or "No draft available.",
                        height=150,
                        disabled=True,
                        key=f"draft_{cand['id']}"
                    )
                    if st.button("Approve & Send Email", key=f"approve_{cand['id']}", type="primary"):
                        approve_res = requests.post(f"{API_URL}/candidates/{cand['id']}/approve", timeout=10)
                        if approve_res.status_code == 200:
                            st.success(f"Action approved and executed for {cand.get('candidate_name')}.")
                            st.rerun()
                        else:
                            st.error(f"Approval failed: {approve_res.text}")
        else:
            st.success("All candidate communications have been reviewed and sent.")
    else:
        st.info("No candidate records found in the database.")

except Exception:
    st.error("Unable to connect to the FastAPI backend. Please ensure the server is running on port 8000.")