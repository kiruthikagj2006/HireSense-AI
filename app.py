
import streamlit as st
import pandas as pd
import plotly.express as px
import re
from datetime import datetime

from modules.resume_parser import extract_resume_text
from modules.matcher import calculate_match


# ---------------- PAGE CONFIG ----------------

st.set_page_config(
    page_title="HireSense AI",
    page_icon="✦",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ---------------- CUSTOM CSS ----------------

st.markdown("""
<style>

@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background:
        radial-gradient(ellipse at 10% 5%, #202050 0%, transparent 35%),
        radial-gradient(ellipse at 90% 20%, #302052 0%, transparent 30%),
        #0b1020;
    color: #f8fafc;
}

[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #151b35, #101426);
    border-right: 1px solid #343b60;
}

[data-testid="stSidebar"] * {
    color: #e2e8f0 !important;
}

.hero {
    padding: 30px;
    border-radius: 22px;
    background: linear-gradient(
        120deg,
        rgba(91, 76, 220, 0.35),
        rgba(20, 184, 166, 0.13)
    );
    border: 1px solid rgba(167, 139, 250, 0.3);
    margin-bottom: 25px;
    animation: appear 0.8s ease;
}

.hero h1 {
    font-size: 38px;
    font-weight: 800;
    color: #ffffff;
    margin-bottom: 5px;
}

.hero p {
    color: #cbd5e1;
    font-size: 15px;
}

.metric-card {
    background: linear-gradient(
        145deg,
        rgba(40, 49, 85, 0.95),
        rgba(24, 31, 57, 0.95)
    );
    padding: 23px;
    border: 1px solid #3b4267;
    border-radius: 18px;
    transition: all 0.3s ease;
    animation: appear 0.7s ease;
}

.metric-card:hover {
    transform: translateY(-6px);
    border-color: #9b8cff;
    box-shadow: 0 12px 35px rgba(100, 80, 255, 0.15);
}

.metric-label {
    color: #a5b4fc;
    font-size: 13px;
    font-weight: 600;
}

.metric-value {
    font-size: 31px;
    font-weight: 800;
    color: #ffffff;
    margin-top: 8px;
}

.section-title {
    font-size: 22px;
    font-weight: 750;
    color: #ffffff;
    margin-top: 25px;
    margin-bottom: 15px;
}

.skill-pill {
    display: inline-block;
    padding: 7px 13px;
    margin: 5px;
    border-radius: 20px;
    background: rgba(99, 102, 241, 0.18);
    border: 1px solid #6366f1;
    color: #c7d2fe;
    font-size: 12px;
}

.success-pill {
    background: rgba(16, 185, 129, 0.12);
    border: 1px solid #10b981;
    color: #6ee7b7;
}

.missing-pill {
    background: rgba(244, 63, 94, 0.12);
    border: 1px solid #f43f5e;
    color: #fda4af;
}

div.stButton > button {
    border: 0;
    border-radius: 12px;
    padding: 12px 20px;
    background: linear-gradient(90deg, #6366f1, #9333ea);
    color: white;
    font-weight: 700;
    transition: 0.3s;
}

div.stButton > button:hover {
    transform: translateY(-2px);
    box-shadow: 0 7px 20px rgba(99, 102, 241, 0.35);
    color: white;
}

.stTextArea textarea, .stTextInput input {
    background-color: #171e36 !important;
    color: white !important;
    border: 1px solid #414a70 !important;
    border-radius: 12px !important;
}

[data-testid="stFileUploader"] {
    background: rgba(31, 41, 75, 0.5);
    border: 1px dashed #818cf8;
    border-radius: 15px;
    padding: 15px;
}

@keyframes appear {
    from {
        opacity: 0;
        transform: translateY(15px);
    }
    to {
        opacity: 1;
        transform: translateY(0);
    }
}

footer {
    visibility: hidden;
}

</style>
""", unsafe_allow_html=True)


# ---------------- SESSION STATE ----------------

if "results" not in st.session_state:
    st.session_state.results = []

if "job_description" not in st.session_state:
    st.session_state.job_description = ""


# ---------------- SIDEBAR ----------------

with st.sidebar:

    st.markdown("# ✦ HireSense AI")
    st.caption("INTELLIGENT RECRUITMENT PLATFORM")

    st.divider()

    page = st.radio(
        "NAVIGATION",
        [
            "Dashboard",
            "Resume Screening",
            "Candidate Reports",
            "About Project"
        ]
    )

    st.divider()

    st.markdown("### System Status")
    st.success("NLP Engine Ready")
    st.success("Matching Engine Ready")

    st.caption("Version 1.0.0")


# ---------------- HEADER ----------------

st.markdown("""
<div class="hero">
    <h1>✦ HireSense AI</h1>
    <p>Intelligent Resume Screening & Job Matching Platform</p>
    <p>Transform resumes into structured, explainable hiring insights.</p>
</div>
""", unsafe_allow_html=True)


# ---------------- HELPER FUNCTIONS ----------------

def metric_card(label, value):
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-label">{label}</div>
        <div class="metric-value">{value}</div>
    </div>
    """, unsafe_allow_html=True)


def show_skills(skills, css_class=""):
    if not skills:
        st.caption("No skills identified.")
        return

    html = ""

    for skill in skills:
        html += (
            f'<span class="skill-pill {css_class}">'
            f'{skill}</span>'
        )

    st.markdown(html, unsafe_allow_html=True)


def extract_evidence(text, skills):
    sentences = re.split(r"(?<=[.!?])\s+", text)
    evidence = []

    for sentence in sentences:
        if any(
            re.search(
                r"(?<!\w)" + re.escape(skill) + r"(?!\w)",
                sentence,
                re.IGNORECASE
            )
            for skill in skills
        ):
            evidence.append(sentence.strip())

        if len(evidence) >= 5:
            break

    return evidence


# ---------------- DASHBOARD ----------------

if page == "Dashboard":

    st.markdown(
        '<div class="section-title">Overview Dashboard</div>',
        unsafe_allow_html=True
    )

    results = st.session_state.results

    total = len(results)

    average = (
        sum(item["match_score"] for item in results) / total
        if total else 0
    )

    strong = sum(
        item["match_score"] >= 70
        for item in results
    )

    total_skills = len(set(
        skill
        for item in results
        for skill in item["matched"]
    ))

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        metric_card("RESUMES ANALYZED", total)

    with c2:
        metric_card("AVERAGE MATCH", f"{average:.1f}%")

    with c3:
        metric_card("MATCHES ABOVE 70%", strong)

    with c4:
        metric_card("UNIQUE MATCHED SKILLS", total_skills)

    st.markdown(
        '<div class="section-title">Recruitment Analytics</div>',
        unsafe_allow_html=True
    )

    if results:

        chart_df = pd.DataFrame([
            {
                "Candidate": item["candidate"],
                "Match Score": item["match_score"]
            }
            for item in results
        ])

        col1, col2 = st.columns(2)

        with col1:
            fig = px.bar(
                chart_df,
                x="Candidate",
                y="Match Score",
                color="Match Score",
                color_continuous_scale="Purples",
                title="Candidate Match Scores"
            )

            fig.update_layout(
                template="plotly_dark",
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)"
            )

            st.plotly_chart(fig, use_container_width=True)

        with col2:
            fig2 = px.histogram(
                chart_df,
                x="Match Score",
                nbins=8,
                title="Match Score Distribution",
                color_discrete_sequence=["#8b5cf6"]
            )

            fig2.update_layout(
                template="plotly_dark",
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)"
            )

            st.plotly_chart(fig2, use_container_width=True)

        st.markdown("### Recent Candidate Results")

        st.dataframe(
            chart_df,
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info(
            "No candidate data yet. Go to Resume Screening "
            "to analyze your first resume."
        )


# ---------------- RESUME SCREENING ----------------

elif page == "Resume Screening":

    st.markdown(
        '<div class="section-title">Resume Screening Workspace</div>',
        unsafe_allow_html=True
    )

    st.write(
        "Upload candidate resumes and provide the job description."
    )

    uploaded_files = st.file_uploader(
        "Upload Resumes (PDF or DOCX)",
        type=["pdf", "docx"],
        accept_multiple_files=True
    )

    job_description = st.text_area(
        "Job Description",
        value=st.session_state.job_description,
        height=220,
        placeholder=(
            "Paste the complete job description here...\n\n"
            "Example: We are looking for a Data Analyst with "
            "Python, SQL, Power BI, Excel and statistics skills."
        )
    )

    st.session_state.job_description = job_description

    st.caption(
        "Only upload resumes you are authorized to process. "
        "Use synthetic or anonymized data for demonstrations."
    )

    if st.button(
        "✦ ANALYZE RESUMES",
        use_container_width=True
    ):

        if not uploaded_files:
            st.error("Please upload at least one resume.")

        elif len(job_description.strip()) < 20:
            st.error("Please enter a detailed job description.")

        else:

            new_results = []

            progress = st.progress(0)
            status = st.empty()

            for index, uploaded_file in enumerate(uploaded_files):

                status.write(
                    f"Analyzing {uploaded_file.name}..."
                )

                try:
                    resume_text = extract_resume_text(
                        uploaded_file
                    )

                    result = calculate_match(
                        resume_text,
                        job_description
                    )

                    evidence = extract_evidence(
                        resume_text,
                        result["matched"]
                    )

                    new_results.append({
                        "candidate": uploaded_file.name,
                        "match_score": result["match_score"],
                        "skill_score": result["skill_score"],
                        "similarity": result["similarity"],
                        "matched": result["matched"],
                        "missing": result["missing"],
                        "resume_skills": result["resume_skills"],
                        "job_skills": result["job_skills"],
                        "evidence": evidence,
                        "notes": "",
                        "review_status": "Pending human review",
                        "analyzed_at": datetime.now().strftime(
                            "%Y-%m-%d %H:%M"
                        )
                    })

                except Exception as error:
                    st.error(
                        f"{uploaded_file.name}: {error}"
                    )

                progress.progress(
                    (index + 1) / len(uploaded_files)
                )

            if new_results:
                st.session_state.results = (
                    st.session_state.results + new_results
                )

                st.success(
                    f"Successfully analyzed {len(new_results)} "
                    "resume(s)."
                )

            status.empty()
            progress.empty()

    # Candidate results

    if st.session_state.results:

        st.markdown("---")
        st.markdown("### Candidate Analysis Results")

        for index, item in enumerate(
            reversed(st.session_state.results)
        ):

            with st.expander(
                f"👤 {item['candidate']} — "
                f"{item['match_score']:.1f}% match",
                expanded=(index == 0)
            ):

                col1, col2, col3 = st.columns(3)

                col1.metric(
                    "Overall Match",
                    f"{item['match_score']:.1f}%"
                )

                col2.metric(
                    "Skill Coverage",
                    f"{item['skill_score']:.1f}%"
                )

                col3.metric(
                    "Text Similarity",
                    f"{item['similarity']:.1f}%"
                )

                st.progress(
                    int(item["match_score"]) / 100
                )

                left, right = st.columns(2)

                with left:
                    st.markdown("#### Matched Skills")
                    show_skills(
                        item["matched"],
                        "success-pill"
                    )

                with right:
                    st.markdown("#### Missing Skills")
                    show_skills(
                        item["missing"],
                        "missing-pill"
                    )

                st.markdown("#### Extracted Resume Skills")
                show_skills(item["resume_skills"])

                st.markdown("#### Resume Evidence")

                if item["evidence"]:
                    for sentence in item["evidence"]:
                        st.markdown(f"- {sentence}")
                else:
                    st.caption(
                        "No matching skill evidence snippets found."
                    )

                st.markdown("#### Human Reviewer Notes")

                item["notes"] = st.text_area(
                    "Reviewer comments",
                    value=item["notes"],
                    key=f"notes_{index}_{item['candidate']}",
                    placeholder="Add your observations..."
                )

                item["review_status"] = st.selectbox(
                    "Review status",
                    [
                        "Pending human review",
                        "Reviewed",
                        "Needs further assessment"
                    ],
                    index=[
                        "Pending human review",
                        "Reviewed",
                        "Needs further assessment"
                    ].index(item["review_status"]),
                    key=f"status_{index}_{item['candidate']}"
                )

                st.caption(
                    "The score is a text-relevance indicator, "
                    "not a hiring recommendation."
                )


# ---------------- REPORTS ----------------

elif page == "Candidate Reports":

    st.markdown(
        '<div class="section-title">Candidate Reports</div>',
        unsafe_allow_html=True
    )

    results = st.session_state.results

    if results:

        report_data = []

        for item in results:
            report_data.append({
                "Candidate": item["candidate"],
                "Match Score": item["match_score"],
                "Skill Coverage": item["skill_score"],
                "TF-IDF Similarity": item["similarity"],
                "Matched Skills": ", ".join(item["matched"]),
                "Missing Skills": ", ".join(item["missing"]),
                "Review Status": item["review_status"],
                "Reviewer Notes": item["notes"],
                "Analysis Date": item["analyzed_at"]
            })

        report_df = pd.DataFrame(report_data)

        st.dataframe(
            report_df,
            use_container_width=True,
            hide_index=True
        )

        csv = report_df.to_csv(index=False).encode("utf-8")

        st.download_button(
            "⬇ Download CSV Report",
            data=csv,
            file_name="HireSense_AI_Report.csv",
            mime="text/csv",
            use_container_width=True
        )

        if st.button("Clear Session Results"):
            st.session_state.results = []
            st.rerun()

    else:
        st.info("No reports available. Analyze resumes first.")


# ---------------- ABOUT ----------------

elif page == "About Project":

    st.markdown("## About HireSense AI")

    st.write("""
    HireSense AI is an NLP-based resume screening and
    job-matching decision-support application.

    ### Core technologies

    - Natural Language Processing
    - Information Extraction
    - TF-IDF
    - Cosine Similarity
    - Skill Matching
    - Interactive Data Visualization

    ### Project objectives

    1. Extract relevant resume information.
    2. Identify job-related skills.
    3. Compare resumes against job descriptions.
    4. Highlight matched and missing requirements.
    5. Support transparent human review.

    ### Privacy and responsible use

    - Obtain candidate consent.
    - Prefer synthetic or anonymized data.
    - Do not use protected characteristics or proxies.
    - Restrict access to uploaded resumes.
    - Avoid unnecessary data retention.
    - Human reviewers make all hiring decisions.
    """)

    st.info(
        "Educational prototype. Matching scores require "
        "validation against human-reviewed examples."
    )


# ---------------- FOOTER ----------------

st.markdown("---")

st.markdown(
    "<center style='color:#94a3b8'>"
    "✦ HireSense AI | Intelligent Recruitment Analytics"
    "<br>Built with Python, NLP and Streamlit"
    "</center>",
    unsafe_allow_html=True
)
