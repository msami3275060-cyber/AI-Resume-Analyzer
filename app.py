
import streamlit as st
import plotly.graph_objects as go
import html
import pandas as pd

from io import BytesIO
from datetime import datetime

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.enums import TA_CENTER
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)

from resume_analyzer import extract_resume_text, analyze_resume


# =====================================
# PAGE CONFIGURATION
# =====================================

st.set_page_config(
    page_title="AI Resume Analyzer",
    page_icon="📄",
    layout="wide"
)


# =====================================
# SESSION STATE
# =====================================

if "analysis_results" not in st.session_state:
    st.session_state["analysis_results"] = None

if "analysis_history" not in st.session_state:
    st.session_state["analysis_history"] = []


# =====================================
# PROFESSIONAL CUSTOM CSS
# =====================================

st.markdown("""
<style>

.stApp {
    background-color: #F5F7FC;
    color: #18233F;
}

.main .block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1250px;
}

.stApp p,
.stApp label,
.stApp li {
    color: #25324B;
}

h1, h2, h3, h4 {
    color: #18233F !important;
    font-weight: 800 !important;
}

.main-title {
    font-size: 42px;
    font-weight: 800;
    color: #18233F;
    margin-bottom: 5px;
}

.subtitle {
    color: #68738A !important;
    font-size: 17px;
}

[data-testid="stSidebar"] {
    background-color: #18233F;
}

[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3,
[data-testid="stSidebar"] p,
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] span {
    color: #FFFFFF !important;
}

[data-testid="stSidebar"] [data-testid="stAlert"] {
    background-color: #293A5B !important;
    border: 1px solid #52688D !important;
}

[data-testid="stSidebar"] [data-testid="stAlert"] * {
    color: #FFFFFF !important;
}

[data-testid="stFileUploader"] {
    background: #FFFFFF;
    padding: 20px;
    border-radius: 15px;
    border: 1px solid #DCE3F0;
}

[data-testid="stFileUploaderDropzone"] {
    background: #F8FAFF !important;
    border: 2px dashed #A5B4FC !important;
    border-radius: 12px;
}

[data-testid="stFileUploaderDropzone"] * {
    color: #25324B !important;
}

[data-testid="stFileUploaderFile"] {
    background-color: #293A5B !important;
    border-radius: 10px;
}

[data-testid="stFileUploaderFile"] * {
    color: #FFFFFF !important;
}

.stTextArea textarea {
    background-color: #FFFFFF !important;
    color: #18233F !important;
    border: 1px solid #CBD5E1 !important;
    border-radius: 12px !important;
    font-size: 15px !important;
}

.stTextArea textarea::placeholder {
    color: #718096 !important;
}

[data-testid="stMetric"] {
    background: #FFFFFF;
    padding: 24px;
    border-radius: 16px;
    border: 1px solid #E2E8F0;
    box-shadow: 0 5px 18px rgba(0,0,0,0.04);
}

[data-testid="stMetricLabel"],
[data-testid="stMetricLabel"] * {
    color: #64748B !important;
}

[data-testid="stMetricValue"] {
    color: #6246EA !important;
    font-size: 30px;
    font-weight: 800;
}

.stButton button,
.stDownloadButton button {
    background: linear-gradient(135deg, #6246EA, #8B5CF6);
    color: #FFFFFF !important;
    border: none;
    border-radius: 12px;
    min-height: 48px;
    font-weight: 700;
    font-size: 15px;
    transition: 0.3s ease;
}

.stButton button *,
.stDownloadButton button * {
    color: #FFFFFF !important;
}

.stButton button:hover,
.stDownloadButton button:hover {
    background: #4932C5;
    transform: translateY(-2px);
    box-shadow: 0 5px 15px rgba(98,70,234,0.25);
}

.skill-card {
    padding: 15px 18px;
    margin-bottom: 12px;
    border-radius: 12px;
    font-size: 16px;
    font-weight: 600;
    display: flex;
    align-items: center;
    gap: 12px;
    transition: 0.2s ease;
}

.skill-card:hover {
    transform: translateX(4px);
}

.found-skill {
    background-color: #D1FAE5;
    border: 1px solid #6EE7B7;
    color: #065F46 !important;
}

.missing-skill {
    background-color: #FEE2E2;
    border: 1px solid #FCA5A5;
    color: #991B1B !important;
}

.recommendation-card {
    background-color: #FFFFFF;
    border: 1px solid #DDD6FE;
    border-left: 5px solid #6246EA;
    border-radius: 10px;
    padding: 15px 18px;
    margin-bottom: 12px;
    color: #25324B !important;
    font-weight: 600;
    font-size: 15px;
}

.footer-text {
    color: #718096 !important;
    text-align: center;
    font-size: 13px;
    padding: 15px;
}

@media (max-width: 768px) {
    .main-title {
        font-size: 30px;
    }

    .subtitle {
        font-size: 14px;
    }

    [data-testid="stMetric"] {
        padding: 14px;
    }
}

</style>
""", unsafe_allow_html=True)


# =====================================
# PDF REPORT GENERATOR
# =====================================

def generate_pdf_report(results):

    buffer = BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=45,
        leftMargin=45,
        topMargin=45,
        bottomMargin=45
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "CustomTitle",
        parent=styles["Title"],
        textColor=colors.HexColor("#6246EA"),
        alignment=TA_CENTER,
        fontSize=24,
        spaceAfter=15
    )

    heading_style = ParagraphStyle(
        "CustomHeading",
        parent=styles["Heading2"],
        textColor=colors.HexColor("#18233F"),
        spaceBefore=15,
        spaceAfter=10
    )

    normal_style = styles["Normal"]
    story = []

    story.append(Paragraph("AI RESUME ANALYZER", title_style))

    story.append(
        Paragraph(
            "Professional Resume Analysis Report",
            ParagraphStyle(
                "Subtitle",
                parent=normal_style,
                alignment=TA_CENTER,
                textColor=colors.grey
            )
        )
    )

    story.append(Spacer(1, 20))

    story.append(
        Paragraph(
            f"Report Date: {datetime.now().strftime('%d-%m-%Y %H:%M')}",
            normal_style
        )
    )

    story.append(Spacer(1, 15))

    story.append(Paragraph("Analysis Overview", heading_style))

    summary_data = [
        ["Resume Match", "Skills Found", "Missing Skills"],
        [
            f"{results['match_score']}%",
            str(results["total_skills"]),
            str(len(results["missing_skills"]))
        ]
    ]

    summary_table = Table(summary_data, colWidths=[165, 165, 165])

    summary_table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#6246EA")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("TEXTCOLOR", (0, 1), (-1, -1), colors.HexColor("#18233F")),
            ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#F1F5F9")),
            ("ALIGN", (0, 0), (-1, -1), "CENTER"),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 11),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 12),
            ("TOPPADDING", (0, 0), (-1, -1), 12),
            ("GRID", (0, 0), (-1, -1), 1, colors.white)
        ])
    )

    story.append(summary_table)

    story.append(Paragraph("Your Skills", heading_style))

    if results["resume_skills"]:
        for skill in results["resume_skills"]:
            story.append(
                Paragraph("&#8226; " + html.escape(skill.title()), normal_style)
            )
    else:
        story.append(Paragraph("No recognized skills found.", normal_style))

    story.append(Paragraph("Missing Skills", heading_style))

    if results["missing_skills"]:
        for skill in results["missing_skills"]:
            story.append(
                Paragraph("&#8226; " + html.escape(skill.title()), normal_style)
            )
    else:
        story.append(
            Paragraph("No missing recognized skills.", normal_style)
        )

    story.append(Paragraph("AI Recommendations", heading_style))

    if results["missing_skills"]:
        for skill in results["missing_skills"]:
            story.append(
                Paragraph(
                    "Recommended: Learn " + html.escape(skill.title()),
                    normal_style
                )
            )
    else:
        story.append(
            Paragraph(
                "Your resume includes all recognized skills.",
                normal_style
            )
        )

    story.append(Spacer(1, 25))

    story.append(
        Paragraph(
            "Disclaimer: This report provides keyword-based and text "
            "similarity analysis. It does not guarantee job selection.",
            styles["Italic"]
        )
    )

    doc.build(story)
    buffer.seek(0)

    return buffer.getvalue()


# =====================================
# HEADER
# =====================================

st.markdown(
    '<div class="main-title">📄 AI Resume Analyzer</div>',
    unsafe_allow_html=True
)

st.markdown(
    '<div class="subtitle">'
    'Smart Resume Screening & Job Matching Platform'
    '</div>',
    unsafe_allow_html=True
)

st.write("")


# =====================================
# SIDEBAR
# =====================================

st.sidebar.title("📄 Resume Analyzer")

st.sidebar.write(
    "Upload your resume and compare it with a job description."
)

st.sidebar.info("Supported format: PDF")

st.sidebar.markdown("---")

st.sidebar.write("🚀 AI-Powered Analysis")
st.sidebar.write("📊 Resume Match Score")
st.sidebar.write("🎯 Skills Detection")
st.sidebar.write("💡 Career Recommendations")
st.sidebar.write("📥 PDF Report Download")
st.sidebar.write("📚 Analysis History")


# =====================================
# RESUME UPLOAD
# =====================================

st.subheader("📁 Upload Your Resume")

uploaded_file = st.file_uploader(
    "Choose your resume PDF",
    type=["pdf"]
)


# =====================================
# JOB DESCRIPTION
# =====================================

st.subheader("💼 Job Description")

job_description = st.text_area(
    "Paste the job description here:",
    height=200,
    placeholder="Enter job requirements, skills and responsibilities..."
)

st.write("")


# =====================================
# ANALYZE BUTTON
# =====================================

if st.button("🚀 Analyze My Resume", use_container_width=True):

    if uploaded_file is None:
        st.error("Please upload your resume first.")

    elif not job_description.strip():
        st.error("Please enter a job description.")

    else:

        try:

            with st.spinner("AI is analyzing your resume..."):

                resume_text = extract_resume_text(uploaded_file)

                if not resume_text.strip():
                    st.error(
                        "No readable text found. "
                        "Please upload a text-based PDF."
                    )
                    st.stop()

                results = analyze_resume(
                    resume_text,
                    job_description
                )

            # Save latest results
            st.session_state["analysis_results"] = results

            # Save history record
            history_record = {
                "Resume Name": uploaded_file.name,
                "Date & Time": datetime.now().strftime(
                    "%d-%m-%Y %I:%M:%S %p"
                ),
                "Match Score": f"{results['match_score']}%",
                "Skills Found": results["total_skills"],
                "Missing Skills": len(results["missing_skills"])
            }

            st.session_state["analysis_history"].append(history_record)

            st.success("Resume Analysis Completed!")

        except Exception as error:
            st.error(f"Analysis Error: {error}")


# =====================================
# DISPLAY LATEST ANALYSIS
# =====================================

if st.session_state["analysis_results"] is not None:

    results = st.session_state["analysis_results"]

    st.divider()
    st.subheader("📊 Analysis Overview")

    col1, col2, col3 = st.columns(3)

    col1.metric("Resume Match", f"{results['match_score']}%")
    col2.metric("Skills Found", results["total_skills"])
    col3.metric("Missing Skills", len(results["missing_skills"]))

    # =================================
    # MATCH SCORE CHART
    # =================================

    st.divider()
    st.subheader("🎯 Resume Match Score")

    fig = go.Figure(
        go.Indicator(
            mode="gauge+number",
            value=results["match_score"],
            number={
                "suffix": "%",
                "font": {"size": 42, "color": "#18233F"}
            },
            title={
                "text": "Text Similarity Score",
                "font": {"size": 20, "color": "#18233F"}
            },
            gauge={
                "axis": {
                    "range": [0, 100],
                    "tickcolor": "#64748B"
                },
                "bar": {"color": "#6246EA"},
                "bgcolor": "#FFFFFF",
                "borderwidth": 2,
                "bordercolor": "#E2E8F0",
                "steps": [
                    {"range": [0, 40], "color": "#FCE4E4"},
                    {"range": [40, 70], "color": "#FFF0CC"},
                    {"range": [70, 100], "color": "#DDF5E7"}
                ]
            }
        )
    )

    fig.update_layout(
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        font_color="#18233F",
        height=350,
        margin=dict(l=40, r=40, t=60, b=30)
    )

    st.plotly_chart(fig, use_container_width=True)

    # =================================
    # SKILLS ANALYSIS
    # =================================

    st.divider()

    left, right = st.columns(2)

    with left:

        st.subheader("✅ Your Skills")

        if results["resume_skills"]:

            for skill in results["resume_skills"]:

                safe_skill = html.escape(skill.title())

                st.markdown(
                    f"""
                    <div class="skill-card found-skill">
                        <span>✅</span>
                        <span>{safe_skill}</span>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

        else:
            st.warning("No recognized skills found.")

    with right:

        st.subheader("⚠️ Missing Skills")

        if results["missing_skills"]:

            for skill in results["missing_skills"]:

                safe_skill = html.escape(skill.title())

                st.markdown(
                    f"""
                    <div class="skill-card missing-skill">
                        <span>⚠️</span>
                        <span>{safe_skill}</span>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

        else:
            st.success("No missing recognized skills!")

    # =================================
    # AI RECOMMENDATIONS
    # =================================

    st.divider()
    st.subheader("💡 AI Recommendations")

    if results["missing_skills"]:

        st.write(
            "Consider developing these skills if they are "
            "relevant to your career goals:"
        )

        for skill in results["missing_skills"]:

            safe_skill = html.escape(skill.title())

            st.markdown(
                f"""
                <div class="recommendation-card">
                    📌 Learn {safe_skill}
                </div>
                """,
                unsafe_allow_html=True
            )

    else:
        st.success(
            "Your resume includes all recognized skills "
            "from this job description."
        )

    # =================================
    # DISCLAIMER
    # =================================

    st.divider()

    st.info(
        "Note: This tool provides text similarity and "
        "keyword-based analysis. It does not guarantee "
        "job selection."
    )


# =====================================
# PDF DOWNLOAD SECTION
# =====================================

if st.session_state["analysis_results"] is not None:

    st.divider()
    st.subheader("📥 Download Your Analysis Report")

    try:

        pdf_report = generate_pdf_report(
            st.session_state["analysis_results"]
        )

        st.download_button(
            label="📄 Download PDF Report",
            data=pdf_report,
            file_name=(
                "Resume_Analysis_Report_"
                + datetime.now().strftime("%Y%m%d_%H%M%S")
                + ".pdf"
            ),
            mime="application/pdf",
            use_container_width=True
        )

    except Exception as error:
        st.error(f"PDF Generation Error: {error}")


# =====================================
# ANALYSIS HISTORY
# =====================================

st.divider()
st.subheader("📚 Resume Analysis History")

st.write(
    "Your previous resume analyses in this current session."
)

history = st.session_state["analysis_history"]

if history:

    history_df = pd.DataFrame(history)

    st.dataframe(
        history_df,
        use_container_width=True,
        hide_index=True
    )

    st.metric(
        "Total Analyses",
        len(history)
    )

    # Download history as CSV
    csv_data = history_df.to_csv(index=False).encode("utf-8")

    st.download_button(
        label="📊 Download History as CSV",
        data=csv_data,
        file_name="Resume_Analysis_History.csv",
        mime="text/csv",
        use_container_width=True
    )

    # Clear history
    if st.button("🗑️ Clear Analysis History"):

        st.session_state["analysis_history"] = []
        st.rerun()

else:

    st.info(
        "No analysis history yet. Analyze your first resume "
        "to see your history here."
    )


# =====================================
# FOOTER
# =====================================

st.divider()

st.markdown(
    '<div class="footer-text">'
    'AI Resume Analyzer | Built with Python, NLP & Streamlit'
    '</div>',
    unsafe_allow_html=True
)
