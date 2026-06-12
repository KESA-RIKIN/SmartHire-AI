import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import os
import io

# Import backend engines
from utils.resume_parser import extract_text_from_pdf
from utils.skill_extractor import compare_skills
from utils.similarity_engine import SimilarityEngine
from utils.ranking_engine import rank_candidates, DEFAULT_WEIGHTS
from utils.insights_engine import generate_candidate_insights
from utils.recommendation_engine import generate_recommendations
from utils.question_generator import generate_personalized_questions
from utils.sample_data import SAMPLE_JDS, SAMPLE_CANDIDATES

# -------------------------------------------------------------
# streamlit Configuration
# -------------------------------------------------------------
st.set_page_config(
    page_title="SmartHire AI | Hiring Intelligence System",
    page_icon="💼",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Premium Custom CSS Injection for modern SaaS look & feel
st.markdown("""
<style>
    /* Import Google Font */
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', sans-serif;
    }
    
    /* Top Bar & App Styling */
    .stApp {
        background-color: #F8FAFC;
    }
    
    /* Custom Card Design */
    .saas-card {
        background-color: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 12px;
        padding: 24px;
        margin-bottom: 24px;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.05), 0 2px 4px -2px rgba(0, 0, 0, 0.05);
    }
    
    /* Sidebar styling tweaks */
    section[data-testid="stSidebar"] {
        background-color: #0F172A !important;
        color: #F8FAFC !important;
    }
    
    section[data-testid="stSidebar"] h1, 
    section[data-testid="stSidebar"] h2, 
    section[data-testid="stSidebar"] h3, 
    section[data-testid="stSidebar"] p, 
    section[data-testid="stSidebar"] label {
        color: #F8FAFC !important;
    }
    
    /* Metric Card Custom Style */
    .metric-card {
        background-color: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-left: 6px solid #4F46E5;
        border-radius: 12px;
        padding: 16px 20px;
        text-align: center;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.03);
    }
    .metric-value {
        font-size: 28px;
        font-weight: 700;
        color: #1E293B;
    }
    .metric-label {
        font-size: 13px;
        font-weight: 600;
        color: #64748B;
        text-transform: uppercase;
        letter-spacing: 0.5px;
    }
    
    /* Custom Badge Styles */
    .badge {
        display: inline-block;
        padding: 4px 12px;
        border-radius: 9999px;
        font-size: 12px;
        font-weight: 600;
        margin: 4px 2px;
    }
    .badge-green { background-color: #DCFCE7; color: #166534; border: 1px solid #BBF7D0; }
    .badge-red { background-color: #FEE2E2; color: #991B1B; border: 1px solid #FCA5A5; }
    .badge-blue { background-color: #DBEAFE; color: #1E40AF; border: 1px solid #BFDBFE; }
    .badge-amber { background-color: #FEF3C7; color: #92400E; border: 1px solid #FDE68A; }
    .badge-slate { background-color: #F1F5F9; color: #334155; border: 1px solid #E2E8F0; }
</style>
""", unsafe_allow_html=True)

# -------------------------------------------------------------
# Cached Model Initialization
# -------------------------------------------------------------
@st.cache_resource(show_spinner="Initializing Sentence Transformer NLP Engine...")
def load_similarity_engine():
    """
    Loads and caches the SentenceTransformer model to avoid reloading on every rerun.
    """
    return SimilarityEngine()

# Pre-load engine
sim_engine = load_similarity_engine()

# -------------------------------------------------------------
# Session State Initialization
# -------------------------------------------------------------
if "job_role" not in st.session_state:
    st.session_state.job_role = "AI Engineer"
if "job_description" not in st.session_state:
    st.session_state.job_description = SAMPLE_JDS["AI Engineer"]
if "candidates" not in st.session_state:
    # Hydrate dashboard with initial high-quality sample data
    st.session_state.candidates = list(SAMPLE_CANDIDATES)
if "weights" not in st.session_state:
    st.session_state.weights = dict(DEFAULT_WEIGHTS)

# -------------------------------------------------------------
# Sidebar Configuration & Filters
# -------------------------------------------------------------
with st.sidebar:
    st.markdown("### 💼 SMARTHIRE AI")
    st.markdown("<p style='font-size: 11px; color: #94A3B8; margin-top: -15px;'>Hiring Intelligence Suite</p>", unsafe_allow_html=True)
    st.write("---")
    
    # Navigation Router
    st.subheader("Navigation")
    page = st.radio(
        "Go To Page",
        options=[
            "Dashboard", 
            "Resume Upload", 
            "Candidate Ranking", 
            "Candidate Analysis", 
            "Interview Generator", 
            "Learning Recommendations"
        ],
        label_visibility="collapsed"
    )
    
    st.write("---")
    
    # Active Role Picker
    st.subheader("Target Job Profile")
    selected_role = st.selectbox(
        "Select Active Role:",
        options=list(SAMPLE_JDS.keys()) + ["Custom Profile"]
    )
    
    # Handle role changes and hydrate description
    if selected_role != "Custom Profile" and selected_role != st.session_state.job_role:
        st.session_state.job_role = selected_role
        st.session_state.job_description = SAMPLE_JDS[selected_role]
        # Reset candidates to match the new role context (using sample candidates matching active JD)
        # Note: In a production setting, changing job description would require recalculating scores.
        # We will handle dynamic recalculation for existing candidates below if JD updates.
        
    st.write("---")
    
    # Configurable Weights for Ranking System
    st.subheader("Ranking Weight Configuration")
    st.caption("Customize algorithm weights to prioritize semantic overlap, specific technical skills, or proven experience.")
    
    w_sem = st.slider("Semantic Alignment Weight", 0.0, 1.0, st.session_state.weights["semantic"], 0.05)
    w_skl = st.slider("Skill Match Weight", 0.0, 1.0, st.session_state.weights["skill"], 0.05)
    w_exp = st.slider("Experience Match Weight", 0.0, 1.0, st.session_state.weights["experience"], 0.05)
    
    # Normalize weights so they sum to 1.0
    sum_w = w_sem + w_skl + w_exp
    if sum_w > 0:
        st.session_state.weights = {
            "semantic": w_sem / sum_w,
            "skill": w_skl / sum_w,
            "experience": w_exp / sum_w
        }
    else:
        st.session_state.weights = dict(DEFAULT_WEIGHTS)
        
    st.write(f"**Normalized Weights:**")
    st.caption(f"Semantic: {st.session_state.weights['semantic']:.2f} | "
               f"Skills: {st.session_state.weights['skill']:.2f} | "
               f"Experience: {st.session_state.weights['experience']:.2f}")
    
    st.write("---")
    st.caption("🟢 System Operational | Local Embedding Cache Active")

# -------------------------------------------------------------
# Helper Function: Recalculate Rankings dynamically
# -------------------------------------------------------------
def refresh_candidate_rankings():
    """
    Recalculates the rankings based on current weights and active JD.
    """
    if not st.session_state.candidates:
        return
        
    # We update semantic scores and ranks
    for cand in st.session_state.candidates:
        # Calculate semantic score dynamically if it wasn't precalculated (e.g. for uploaded files)
        # or if job description changed
        if "semantic_score" not in cand or "last_computed_jd" not in cand or cand["last_computed_jd"] != st.session_state.job_description:
            cand["semantic_score"] = sim_engine.calculate_similarity(cand["text"], st.session_state.job_description)
            cand["last_computed_jd"] = st.session_state.job_description
            
    # Rank candidates using our configured weights
    ranked_list = rank_candidates(
        st.session_state.candidates, 
        st.session_state.job_description,
        weights=st.session_state.weights
    )
    st.session_state.candidates = ranked_list

# Trigger initial calculation check
refresh_candidate_rankings()

# -------------------------------------------------------------
# PAGE ROUTING
# -------------------------------------------------------------

# Top Header Layout (Common for all pages)
st.markdown(f"""
<div style='display: flex; justify-content: space-between; align-items: center; margin-bottom: 24px; padding-bottom: 12px; border-bottom: 1px solid #E2E8F0;'>
    <div>
        <h1 style='margin: 0; color: #0F172A; font-size: 28px;'>SmartHire AI</h1>
        <p style='margin: 4px 0 0 0; color: #64748B; font-size: 14px;'>Hiring Intelligence Dashboard / Target Profile: <strong>{st.session_state.job_role}</strong></p>
    </div>
    <div style='text-align: right;'>
        <span class="badge badge-blue">SaaS Version 2.1</span>
        <span class="badge badge-slate">Weights: {st.session_state.weights['semantic']*100:.0f}% Sem | {st.session_state.weights['skill']*100:.0f}% Skill | {st.session_state.weights['experience']*100:.0f}% Exp</span>
    </div>
</div>
""", unsafe_allow_html=True)

# -------------------------------------------------------------
# PAGE 1: DASHBOARD
# -------------------------------------------------------------
if page == "Dashboard":
    if not st.session_state.candidates:
        st.warning("⚠️ No candidates processed yet. Please go to the **Resume Upload** page to parse candidates.")
    else:
        # Calculate Aggregates
        cands_df = pd.DataFrame(st.session_state.candidates)
        total_cands = len(cands_df)
        avg_fit = cands_df["final_score"].mean() * 100
        avg_exp = cands_df["experience_score"].mean() * 100
        best_cand = cands_df.iloc[0] # Sorted desc
        
        # Row 1: KPI Metrics
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-value">{total_cands}</div>
                <div class="metric-label">Total Candidates</div>
            </div>
            """, unsafe_allow_html=True)
        with col2:
            st.markdown(f"""
            <div class="metric-card" style="border-left-color: #10B981;">
                <div class="metric-value">{avg_fit:.1f}%</div>
                <div class="metric-label">Average Match Score</div>
            </div>
            """, unsafe_allow_html=True)
        with col3:
            st.markdown(f"""
            <div class="metric-card" style="border-left-color: #F59E0B;">
                <div class="metric-value">{avg_exp:.1f}%</div>
                <div class="metric-label">Avg Experience Score</div>
            </div>
            """, unsafe_allow_html=True)
        with col4:
            st.markdown(f"""
            <div class="metric-card" style="border-left-color: #EC4899;">
                <div class="metric-value" style="font-size: 20px; padding: 5px 0;">{best_cand['name']}</div>
                <div class="metric-label">Top Fit Candidate</div>
            </div>
            """, unsafe_allow_html=True)
            
        st.write("")
        st.write("")
        
        # Row 2: Analytics Charts
        st.subheader("📊 Recruiter Insights Dashboard")
        
        col_chart1, col_chart2 = st.columns(2)
        
        with col_chart1:
            # Chart 1: Candidate Score Breakdown
            fig1 = go.Figure()
            fig1.add_trace(go.Bar(
                name="Semantic Similarity",
                x=cands_df["name"],
                y=cands_df["semantic_score"] * 100,
                marker_color="#6366F1"
            ))
            fig1.add_trace(go.Bar(
                name="Skill Match",
                x=cands_df["name"],
                y=cands_df["skill_score"] * 100,
                marker_color="#10B981"
            ))
            fig1.add_trace(go.Bar(
                name="Experience Score",
                x=cands_df["name"],
                y=cands_df["experience_score"] * 100,
                marker_color="#F59E0B"
            ))
            fig1.add_trace(go.Scatter(
                name="Final Match Score (%)",
                x=cands_df["name"],
                y=cands_df["final_score"] * 100,
                mode="lines+markers",
                marker=dict(size=10, borderwidth=2, color="#EF4444")
            ))
            fig1.update_layout(
                title="Candidate Match Dimensions Comparison",
                barmode="group",
                yaxis_title="Score (%)",
                xaxis_title="Candidate",
                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
                plot_bgcolor="rgba(0,0,0,0)",
                paper_bgcolor="rgba(0,0,0,0)",
                yaxis=dict(gridcolor="#F1F5F9")
            )
            st.plotly_chart(fig1, use_container_width=True)
            
            # Chart 2: Skill Match Distribution
            # Count occurrences of matched skills
            all_matched = []
            for c in st.session_state.candidates:
                all_matched.extend(c["matched_skills"])
            
            if all_matched:
                skill_counts = pd.Series(all_matched).value_counts().reset_index()
                skill_counts.columns = ["Skill", "Count"]
                
                fig2 = px.bar(
                    skill_counts,
                    x="Count",
                    y="Skill",
                    orientation="h",
                    title="Matched Skills Frequency in Candidate Pool",
                    color_discrete_sequence=["#10B981"]
                )
                fig2.update_layout(
                    plot_bgcolor="rgba(0,0,0,0)",
                    paper_bgcolor="rgba(0,0,0,0)",
                    xaxis=dict(gridcolor="#F1F5F9", tickinterval=1)
                )
                st.plotly_chart(fig2, use_container_width=True)
            else:
                st.info("No skill matches detected yet to plot frequency.")
                
        with col_chart2:
            # Chart 3: Match Score Distribution
            fig3 = px.bar(
                cands_df,
                x="name",
                y=cands_df["final_score"] * 100,
                title="Overall Match Score Distribution",
                labels={"name": "Candidate", "y": "Match Score (%)"},
                color="final_score",
                color_continuous_scale=px.colors.sequential.Viridis
            )
            fig3.update_layout(
                plot_bgcolor="rgba(0,0,0,0)",
                paper_bgcolor="rgba(0,0,0,0)",
                yaxis=dict(gridcolor="#F1F5F9")
            )
            st.plotly_chart(fig3, use_container_width=True)
            
            # Chart 4: Experience Coverage Analysis
            categories = ["internship", "ai_ml", "cloud", "software_dev"]
            cat_labels = ["Internship", "AI / ML", "Cloud Systems", "Software Dev"]
            counts = [sum(1 for c in st.session_state.candidates if c["experience_breakdown"].get(cat, False)) for cat in categories]
            
            fig4 = px.bar(
                x=cat_labels,
                y=counts,
                title="Experience Track Coverage in Candidate Pool",
                labels={"x": "Experience Track", "y": "Candidate Count"},
                color=counts,
                color_continuous_scale=px.colors.sequential.Cividis
            )
            fig4.update_layout(
                plot_bgcolor="rgba(0,0,0,0)",
                paper_bgcolor="rgba(0,0,0,0)",
                yaxis=dict(gridcolor="#F1F5F9", tickinterval=1)
            )
            st.plotly_chart(fig4, use_container_width=True)

        st.write("---")
        # Row 3: Top Ranked Candidate List
        st.subheader("🏆 Leaderboard - High Fit Candidates")
        for idx, row in cands_df.head(3).iterrows():
            badge_color = "badge-green" if row['final_score'] >= 0.75 else "badge-blue"
            st.markdown(f"""
            <div style="background-color: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 8px; padding: 16px; margin-bottom: 12px; display: flex; justify-content: space-between; align-items: center;">
                <div style="display: flex; align-items: center; gap: 15px;">
                    <div style="background-color: #F1F5F9; border-radius: 50%; width: 40px; height: 40px; display: flex; justify-content: center; align-items: center; font-weight: 700; color: #1E293B;">
                        #{row['rank']}
                    </div>
                    <div>
                        <strong style="font-size: 16px; color: #1E293B;">{row['name']}</strong>
                        <div style="font-size: 12px; color: #64748B; margin-top: 2px;">File: {row['file_name']}</div>
                    </div>
                </div>
                <div style="display: flex; gap: 15px; align-items: center;">
                    <div style="text-align: right;">
                        <span class="badge {badge_color}" style="font-size: 14px; padding: 6px 12px;">{row['final_score']*100:.1f}% Match</span>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)

# -------------------------------------------------------------
# PAGE 2: RESUME UPLOAD
# -------------------------------------------------------------
elif page == "Resume Upload":
    col_input, col_process = st.columns([1, 1])
    
    with col_input:
        st.subheader("📋 Define Job Description")
        st.caption("Customize the job requirements below. Changes will recalculate similarity embeddings in real time.")
        
        # Pasting Job Description
        jd_text = st.text_area(
            "Job Description Text:",
            value=st.session_state.job_description,
            height=280
        )
        
        # Save Button
        if jd_text != st.session_state.job_description:
            st.session_state.job_description = jd_text
            # Trigger recalculation
            refresh_candidate_rankings()
            st.success("✅ Job Description updated! All candidate similarity scores recalculated.")
            
        st.write("")
        st.markdown("### Target Skills Identified:")
        temp_skills = compare_skills("", st.session_state.job_description)
        jd_flat_skills = temp_skills["jd_skills"]
        
        found_any = False
        for cat, skills in jd_flat_skills.items():
            if skills:
                st.write(f"**{cat}:** " + " ".join([f'<span class="badge badge-slate">{s}</span>' for s in skills]), unsafe_allow_html=True)
                found_any = True
        if not found_any:
            st.caption("No predefined taxonomy skills matched in the Job Description yet. Match will rely solely on Sentence embeddings.")
            
    with col_process:
        st.subheader("📤 Upload Resumes")
        st.caption("Upload one or multiple PDF resumes. System will parse details and compare against the active Job Profile.")
        
        uploaded_files = st.file_uploader(
            "Choose PDF resumes...",
            type=["pdf"],
            accept_multiple_files=True
        )
        
        process_btn = st.button("🚀 Process & Screen Resumes", use_container_width=True, type="primary")
        
        if process_btn and uploaded_files:
            new_candidates_added = []
            
            with st.spinner("Screening files... Extracting text and running semantic models."):
                for upload_file in uploaded_files:
                    # Check if file is already processed to prevent duplicate additions
                    is_dup = False
                    for existing in st.session_state.candidates:
                        if existing["file_name"] == upload_file.name:
                            is_dup = True
                            break
                    if is_dup:
                        st.info(f"Skipping '{upload_file.name}' - Already processed.")
                        continue
                        
                    # 1. Parse text
                    parse_result = extract_text_from_pdf(upload_file)
                    
                    if not parse_result["success"]:
                        st.error(f"❌ Error parsing {upload_file.name}: {parse_result['error']}")
                        continue
                        
                    raw_text = parse_result["text"]
                    
                    # Compute semantic score using similarities
                    sim_score = sim_engine.calculate_similarity(raw_text, st.session_state.job_description)
                    
                    # Create dictionary structure for ranking
                    cand_dict = {
                        "text": raw_text,
                        "file_name": upload_file.name,
                        "semantic_score": sim_score,
                        "last_computed_jd": st.session_state.job_description
                    }
                    
                    new_candidates_added.append(cand_dict)
                    
            if new_candidates_added:
                # Merge new candidates into the list
                st.session_state.candidates.extend(new_candidates_added)
                # Recalculate rankings and weights
                refresh_candidate_rankings()
                st.success(f"🎉 Successfully screened and indexed {len(new_candidates_added)} new resume(s)!")
            else:
                st.warning("No new resumes were parsed. Make sure they are not duplicates and are valid PDFs.")
                
        # List of parsed candidate resumes
        st.write("")
        st.subheader("Processed Resumes Pool")
        if not st.session_state.candidates:
            st.caption("No candidates loaded.")
        else:
            for c in st.session_state.candidates:
                with st.expander(f"📄 {c['name']} ({c['file_name']}) - Preview"):
                    st.write(f"**Parsed Words:** {len(c['text'].split())}")
                    st.write(f"**Extracted Skills:**")
                    c_flat_skills = []
                    for cat, s_list in c["candidate_skills"].items():
                        c_flat_skills.extend(s_list)
                    if c_flat_skills:
                        st.write(" ".join([f'<span class="badge badge-slate">{s}</span>' for s in c_flat_skills]), unsafe_allow_html=True)
                    else:
                        st.caption("No standard skills detected.")
                    st.text_area("Cleaned Resume Text Snippet:", value=c['text'][:1000] + "...", height=150, disabled=True)

# -------------------------------------------------------------
# PAGE 3: CANDIDATE RANKING
# -------------------------------------------------------------
elif page == "Candidate Ranking":
    if not st.session_state.candidates:
        st.warning("⚠️ No candidates processed yet. Please go to the **Resume Upload** page to parse candidates.")
    else:
        st.subheader("🏆 Candidate Fit Rankings")
        st.caption("Dynamic score computation using configured weights. Double click any row or sort by column to analyze.")
        
        # Filter settings
        col_f1, col_f2 = st.columns([2, 1])
        with col_f1:
            threshold = st.slider("Filter: Minimum Overall Fit Score (%)", 0, 100, 40)
        with col_f2:
            search_query = st.text_input("🔍 Search Candidate Name:", "")
            
        # Compile dataframe
        cands_data = []
        for c in st.session_state.candidates:
            cands_data.append({
                "Rank": c["rank"],
                "Candidate Name": c["name"],
                "Final Score": c["final_score"],
                "Semantic score": c["semantic_score"],
                "Skill score": c["skill_score"],
                "Experience score": c["experience_score"],
                "Matched Skills": ", ".join(c["matched_skills"]),
                "Missing Skills": ", ".join(c["missing_skills"])
            })
            
        df = pd.DataFrame(cands_data)
        
        # Apply filters
        df_filtered = df[df["Final Score"] * 100 >= threshold]
        if search_query:
            df_filtered = df_filtered[df_filtered["Candidate Name"].str.contains(search_query, case=False)]
            
        # Top Podiums (First 3)
        st.write("")
        st.markdown("### 🥇 Top Tier Talent Pedestal")
        
        ped_cols = st.columns(3)
        for i, row in df.head(3).iterrows():
            with ped_cols[i]:
                badge_lbl = "🥇 Rank #1" if i == 0 else "🥈 Rank #2" if i == 1 else "🥉 Rank #3"
                border_color = "#F59E0B" if i == 0 else "#94A3B8" if i == 1 else "#B45309"
                st.markdown(f"""
                <div style="background-color: #FFFFFF; border: 2px solid {border_color}; border-radius: 12px; padding: 20px; text-align: center; box-shadow: 0 4px 10px rgba(0,0,0,0.05);">
                    <div style="font-size: 14px; font-weight: 700; color: {border_color}; text-transform: uppercase;">{badge_lbl}</div>
                    <div style="font-size: 20px; font-weight: 700; margin: 10px 0; color: #0F172A;">{row['Candidate Name']}</div>
                    <div style="font-size: 32px; font-weight: 800; color: #4F46E5;">{row['Final Score']*100:.1f}%</div>
                    <div style="font-size: 12px; color: #64748B; margin-top: 5px;">Skills matched: {len(row['Matched Skills'].split(', ')) if row['Matched Skills'] else 0}</div>
                </div>
                """, unsafe_allow_html=True)
                
        st.write("")
        st.write("")
        
        # Table view
        st.subheader("Consolidated Ranking Table")
        st.dataframe(
            df_filtered,
            column_config={
                "Final Score": st.column_config.ProgressColumn(
                    "Final Fit Score",
                    format="%.2f",
                    min_value=0.0,
                    max_value=1.0
                ),
                "Semantic score": st.column_config.NumberColumn("Semantic Overlap", format="%.2f"),
                "Skill score": st.column_config.NumberColumn("Skills Score", format="%.2f"),
                "Experience score": st.column_config.NumberColumn("Experience Score", format="%.2f"),
            },
            hide_index=True,
            use_container_width=True
        )

# -------------------------------------------------------------
# PAGE 4: CANDIDATE ANALYSIS
# -------------------------------------------------------------
elif page == "Candidate Analysis":
    if not st.session_state.candidates:
        st.warning("⚠️ No candidates processed yet. Please go to the **Resume Upload** page to parse candidates.")
    else:
        st.subheader("🔍 Deep Candidate Analysis")
        st.caption("AI-powered fit recommendations, operational risk checks, and semantic alignment validation.")
        
        # Candidate Picker
        candidate_names = [c["name"] for c in st.session_state.candidates]
        selected_name = st.selectbox("Choose Candidate for Analysis:", options=candidate_names)
        
        # Fetch candidate data
        cand = next(c for c in st.session_state.candidates if c["name"] == selected_name)
        
        # Calculate insights
        insights = generate_candidate_insights(cand)
        
        # Layout columns
        col_meta, col_summary = st.columns([1, 2])
        
        with col_meta:
            # Fit Badge
            rec_color = "#10B981" if cand['final_score'] >= 0.80 else "#3B82F6" if cand['final_score'] >= 0.60 else "#F59E0B" if cand['final_score'] >= 0.45 else "#EF4444"
            st.markdown(f"""
            <div style="background-color: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 12px; padding: 24px; text-align: center; box-shadow: 0 4px 6px rgba(0,0,0,0.03);">
                <div style="font-size: 14px; font-weight: 600; color: #64748B; text-transform: uppercase;">Overall Fit Rating</div>
                <div style="font-size: 48px; font-weight: 800; color: #4F46E5; margin: 10px 0;">{cand['final_score']*100:.1f}%</div>
                <div style="background-color: {rec_color}22; color: {rec_color}; font-weight: 700; padding: 8px 16px; border-radius: 8px; font-size: 14px; display: inline-block; border: 1px solid {rec_color}44;">
                    {insights['hiring_recommendation']}
                </div>
                <div style="margin-top: 20px; border-top: 1px solid #F1F5F9; padding-top: 15px; text-align: left;">
                    <div style="font-size: 12px; color: #64748B; font-weight: 600; text-transform: uppercase;">System Risk Assessment</div>
                    <div style="font-size: 16px; font-weight: 700; color: {'#EF4444' if insights['risk_level'] == 'High' else '#F59E0B' if insights['risk_level'] == 'Medium' else '#10B981'}; margin-top: 5px;">
                        {insights['risk_level']} Risk
                    </div>
                    <div style="font-size: 12px; color: #475569; margin-top: 4px; line-height: 1.4;">{insights['risk_explanation']}</div>
                </div>
            </div>
            """, unsafe_allow_html=True)
            
            # Experience checklist
            st.write("")
            with st.container():
                st.markdown("""
                <div style="background-color: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 12px; padding: 20px; box-shadow: 0 4px 6px rgba(0,0,0,0.03);">
                    <strong style="color: #1E293B;">Verified Experience Profiles</strong>
                    <div style="margin-top: 12px; display: flex; flex-direction: column; gap: 8px;">
                """, unsafe_allow_html=True)
                for exp_type, has_exp in cand["experience_breakdown"].items():
                    if exp_type != "score":
                        symbol = "✅" if has_exp else "❌"
                        name_lbl = exp_type.replace("_", " ").title()
                        st.markdown(f"<div style='font-size: 13px; color: #334155;'>{symbol} {name_lbl} Track</div>", unsafe_allow_html=True)
                st.markdown("</div></div>", unsafe_allow_html=True)
                
        with col_summary:
            st.markdown(f"""
            <div style="background-color: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 12px; padding: 24px; min-height: 330px; box-shadow: 0 4px 6px rgba(0,0,0,0.03);">
                <h3 style="margin-top: 0; color: #1E293B;">Hiring Summary Profile</h3>
                <p style="font-size: 14px; color: #334155; line-height: 1.6; margin-bottom: 20px;">{insights['summary']}</p>
                
                <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 20px;">
                    <div>
                        <strong style="color: #166534; font-size: 14px;">Key Strengths (Verified Alignment)</strong>
                        <ul style="font-size: 13px; color: #374151; padding-left: 20px; margin-top: 8px; line-height: 1.5;">
                            {"".join([f"<li>{s}</li>" for s in insights['strengths']])}
                        </ul>
                    </div>
                    <div>
                        <strong style="color: #991B1B; font-size: 14px;">Identified Gaps (Potential Gaps)</strong>
                        <ul style="font-size: 13px; color: #374151; padding-left: 20px; margin-top: 8px; line-height: 1.5;">
                            {"".join([f"<li>{g}</li>" for g in insights['gaps']])}
                        </ul>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)
            
        st.write("---")
        
        # Explainable AI report block
        st.markdown(insights["xai_narrative"])

# -------------------------------------------------------------
# PAGE 5: INTERVIEW GENERATOR
# -------------------------------------------------------------
elif page == "Interview Generator":
    if not st.session_state.candidates:
        st.warning("⚠️ No candidates processed yet. Please go to the **Resume Upload** page to parse candidates.")
    else:
        st.subheader("💬 Tailored Technical Interview Guide")
        st.caption("Heuristic technical interview question generator matching the candidate's verified skills portfolio.")
        
        # Selector
        candidate_names = [c["name"] for c in st.session_state.candidates]
        selected_name = st.selectbox("Select Candidate for Interview Guide:", options=candidate_names)
        
        # Fetch candidate details
        cand = next(c for c in st.session_state.candidates if c["name"] == selected_name)
        
        col_details, col_qs = st.columns([1, 2])
        
        with col_details:
            st.markdown(f"""
            <div style="background-color: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 12px; padding: 24px; box-shadow: 0 4px 6px rgba(0,0,0,0.03);">
                <h3 style="margin-top:0; color:#1E293B;">{cand['name']}</h3>
                <p style="font-size:13px; color:#64748B;">Evaluating skills for customized question creation.</p>
                <hr style="border: 0; border-top: 1px solid #F1F5F9; margin: 15px 0;" />
                <div style="font-size:12px; font-weight:600; color:#64748B; text-transform:uppercase;">Verified Skills Pool:</div>
                <div style="margin-top: 8px;">
            """, unsafe_allow_html=True)
            if cand['matched_skills']:
                st.write(" ".join([f'<span class="badge badge-green">{s}</span>' for s in cand['matched_skills']]), unsafe_allow_html=True)
            else:
                st.caption("No standard skills matched.")
            st.markdown("</div></div>", unsafe_allow_html=True)
            
        with col_qs:
            st.write("**Personalized Interview Questions**")
            
            # Question amount setting
            num_q = st.slider("Number of questions to generate:", 3, 8, 5)
            
            # Render Questions
            questions = generate_personalized_questions(cand["matched_skills"], num_questions=num_q)
            
            for idx, q in enumerate(questions):
                st.markdown(f"""
                <div style="background-color: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 8px; padding: 16px; margin-bottom: 12px; box-shadow: 0 2px 4px rgba(0,0,0,0.02); border-left: 4px solid #4F46E5;">
                    <div style="font-size:11px; font-weight:700; color:#64748B; text-transform:uppercase;">Question #{idx+1}</div>
                    <div style="font-size:14px; font-weight:500; color:#1E293B; margin-top:5px; line-height: 1.5;">{q}</div>
                </div>
                """, unsafe_allow_html=True)
                
            # Copy friendly text area
            st.write("")
            copy_text = "\n".join([f"{i+1}. {q}" for i, q in enumerate(questions)])
            st.text_area("📋 Copy Interview Questions:", value=copy_text, height=120)

# -------------------------------------------------------------
# PAGE 6: LEARNING RECOMMENDATIONS
# -------------------------------------------------------------
elif page == "Learning Recommendations":
    if not st.session_state.candidates:
        st.warning("⚠️ No candidates processed yet. Please go to the **Resume Upload** page to parse candidates.")
    else:
        st.subheader("🎓 Skill Gap Recommendation Engine")
        st.caption("Automated upskilling roadmap matching the candidate's technical gaps against the Job Description.")
        
        # Selector
        candidate_names = [c["name"] for c in st.session_state.candidates]
        selected_name = st.selectbox("Select Candidate for Recommendations:", options=candidate_names)
        
        # Fetch candidate
        cand = next(c for c in st.session_state.candidates if c["name"] == selected_name)
        
        # Run recommendation engine
        recs = generate_recommendations(cand["missing_skills"])
        
        # Layout columns
        col_gap, col_roadmap = st.columns([1, 2.5])
        
        with col_gap:
            st.markdown(f"""
            <div style="background-color: #FFFFFF; border: 1px solid #E2E8F0; border-radius: 12px; padding: 24px; box-shadow: 0 4px 6px rgba(0,0,0,0.03);">
                <h4 style="margin-top:0; color:#1E293B;">Gaps Analysis</h4>
                <p style="font-size:13px; color:#64748B; margin-bottom: 15px;">Skills missing based on Job requirements:</p>
            """, unsafe_allow_html=True)
            
            if cand['missing_skills']:
                st.write(" ".join([f'<span class="badge badge-red">{s}</span>' for s in cand['missing_skills']]), unsafe_allow_html=True)
            else:
                st.write('<span class="badge badge-green">No Gaps Detected!</span>', unsafe_allow_html=True)
                
            st.markdown("</div>", unsafe_allow_html=True)
            
        with col_roadmap:
            if not recs["has_gaps"]:
                st.success(recs["message"])
            else:
                st.write(f"**Targeted Learning Roadmap & Recommendations**")
                
                # Render recommendation cards
                for skill_name, rec_details in recs["recommendations"].items():
                    with st.expander(f"📚 Upskilling Track: {skill_name}", expanded=True):
                        st.markdown(f"""
                        <div style="padding: 10px 0;">
                            <div style="margin-bottom: 12px;">
                                <strong style="color: #4F46E5; font-size:14px;">🎓 Recommended Core Courses:</strong>
                                <ul style="margin-top:5px; font-size:13px; line-height:1.5;">
                                    {"".join([f"<li><strong>{course['title']}</strong> - <em>{course['platform']}</em></li>" for course in rec_details['courses']])}
                                </ul>
                            </div>
                            <div style="margin-bottom: 12px;">
                                <strong style="color: #0F172A; font-size:14px;">💻 Recommended Hands-on Projects:</strong>
                                <ul style="margin-top:5px; font-size:13px; line-height:1.5;">
                                    {"".join([f"<li>{project}</li>" for project in rec_details['projects']])}
                                </ul>
                            </div>
                            <div>
                                <strong style="color: #64748B; font-size:14px;">🔗 Core Reference Documentation:</strong><br/>
                                <a href="{rec_details['documentation']}" target="_blank" style="font-size: 13px; color: #3B82F6; text-decoration: none; font-weight:600;">
                                    Official {skill_name} Guide & Docs →
                                </a>
                            </div>
                        </div>
                        """, unsafe_allow_html=True)

# -------------------------------------------------------------
# App Footer Section
# -------------------------------------------------------------
st.markdown("""
<div style='margin-top: 60px; padding: 20px 0; border-top: 1px solid #E2E8F0; text-align: center;'>
    <p style='color: #94A3B8; font-size: 12px; margin: 0;'>
        SmartHire AI Hiring Intelligence System &copy; 2026. Made with ❤️ for Recruiters, ML Engineers, and Tech Leads.
    </p>
</div>
""", unsafe_allow_html=True)
