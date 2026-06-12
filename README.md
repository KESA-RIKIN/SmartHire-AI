# SmartHire AI – Intelligent Recruitment Intelligence & Candidate Ranking System

SmartHire AI is a production-ready, full-stack AI recruitment platform that automates resume screening, identifies technical skill gaps, and ranks candidates using deep learning semantic representations. It transforms resume analysis from a basic keyword checker into a multi-dimensional hiring intelligence suite.

---

## 📌 Problem Statement

Traditional Applicant Tracking Systems (ATS) rely heavily on exact keyword matching, which leads to major recruiting inefficiencies:
1. **False Negatives**: Qualified candidates with equivalent synonyms (e.g., "Deep Learning" vs. "Neural Networks") are filtered out.
2. **Keyword Stuffing**: Candidates who write long lists of keywords are ranked higher, even without relevant experience.
3. **Lack of Explainability**: Recruiters receive match scores but cannot determine *why* the model scored a candidate a certain way.
4. **No Upskilling Path**: Standard systems reject candidates with minor skill gaps without providing a path to bridge those gaps.

---

## 💡 The Solution

SmartHire AI resolves these challenges through a hybrid semantic-skill-experience architecture:
* **Contextual Comprehension**: Uses dense vector representations from the **`all-MiniLM-L6-v2` Sentence Transformer** to capture semantic similarity between resumes and job requirements.
* **Hybrid Score Modeling**: Employs a customizable formula weighting semantic context (70%), key technical skills (20%), and structured industry track experiences (10%).
* **Explainable AI (XAI)**: Generates human-readable alignment reports detailing candidate strengths, weaknesses, and risk factors.
* **Intelligent Upskilling**: Suggests targeted learning paths (courses, projects, and official docs) for every identified skill gap.

---

## 🚀 Key Features

* **Interactive Recruiter Dashboard**: High-level KPIs showing total candidates, average match ratings, and top-tier talent. Includes Plotly visualizations for score distributions, skill match comparisons, and track coverage.
* **Robust PDF Ingestion Pipeline**: Parsers utilizing `pdfplumber` with automated fallbacks to `pypdf` to handle corrupted or scan-only files.
* **Custom Weight Configuration**: A real-time control system allowing recruiters to adjust algorithm weights in the sidebar.
* **Tailored Screening Guides**: Dynamic technical interview questions generated in a round-robin format based on candidate skills.
* **Multi-Page App Navigation**: Modular layouts for Dashboard, Upload, Ranking, Analysis, Interview prep, and Learning Recommendations.

---

## 🛠️ System Architecture & Data Flow

SmartHire AI decoupling separates the Streamlit interface from the Python core backend:

```mermaid
graph TD
    %% Files
    PDFs[Uploaded PDF Resumes] -->|Extract Text| Parser[resume_parser.py]
    Parser -->|Cleaned Text| Extractor[skill_extractor.py]
    Parser -->|Cleaned Text| Sim[similarity_engine.py]
    
    %% Similarity & Skills
    JD[Job Description Input] -->|Compute Vectors| Sim
    JD -->|Extract Skills| Extractor
    
    %% Scoring
    Sim -->|Semantic Score| Rank[ranking_engine.py]
    Extractor -->|Matched & Missing| Rank
    
    %% Experience
    Parser -->|Context Analysis| Rank
    Note right of Rank: Experience Relevance Engine:<br/>Checks Internship, AI/ML, Cloud, SWE
    
    %% Outputs
    Rank -->|Consolidated Record| Insights[insights_engine.py]
    Rank -->|Missing Skills| Rec[recommendation_engine.py]
    Extractor -->|Matched Skills| QGen[question_generator.py]
    
    %% UI
    Insights -->|XAI & Recommendations| UI[app.py - Streamlit UI]
    Rec -->|Upskilling Roadmap| UI
    QGen -->|Screening Questions| UI
```

---

## 🧠 Machine Learning & NLP Concepts

* **Sentence Transformers**: Generates 384-dimensional dense vectors using the pre-trained `all-MiniLM-L6-v2` model, mapping text to a continuous vector space where semantically similar items are grouped close together.
* **Vector Embeddings & Cosine Similarity**: Evaluates semantic alignment by measuring the cosine angle between the resume embedding vector and job description vector:
  $$\text{Similarity}(A, B) = \frac{A \cdot B}{\|A\| \|B\|}$$
* **Heuristic Ranking Systems**: Employs normalized weighting vectors to merge deep similarity metrics with categorical boolean features (skills) and experience flags.
* **Recommendation Systems**: Builds directed mappings between target nodes (missing skills) and educational pathways (courses, practical challenges).
* **Explainable AI (XAI)**: Demystifies model scoring by translating vector distances and match arrays into natural language reasoning cards.

---

## 📂 Project Structure

```text
SmartHireAI/
├── app.py                       # Streamlit multi-page interface and UI router
├── requirements.txt             # Project requirements and dependencies
├── README.md                    # Portfolio documentation
├── data/
│   └── .gitkeep                 # Resume upload cache directory
├── assets/
│   └── screenshots/
│       └── .gitkeep             # UI screenshot assets
└── utils/
    ├── resume_parser.py         # Ingestion engine (pdfplumber + pypdf)
    ├── skill_extractor.py       # Technical skill taxonomy extractor
    ├── similarity_engine.py     # Sentence embedding & similarity engine
    ├── ranking_engine.py        # Weighted final score & experience tracking
    ├── insights_engine.py       # Hiring recommendations & XAI generator
    ├── recommendation_engine.py # Skills gap course and project adviser
    ├── question_generator.py    # Custom technical question builder
    └── sample_data.py           # Preloaded datasets for immediate preview
```

---

## ⚙️ Installation & Running Locally

### 1. Clone the repository
```bash
git clone https://github.com/yourusername/SmartHireAI.git
cd SmartHireAI
```

### 2. Install Dependencies
If you run into SSL certificate issues on your network, use the trusted host configuration:
```bash
pip install --trusted-host pypi.org --trusted-host files.pythonhosted.org -r requirements.txt
```

### 3. Start the Application
```bash
streamlit run app.py
```
Open your browser and navigate to `http://localhost:8501`.

---

## 📸 Capturing Screenshots for Your Portfolio

To present a professional portfolio, capture screenshots of the following pages and save them to the `assets/screenshots/` directory:

1. **Dashboard (`assets/screenshots/1_dashboard.png`)**: Show the overall KPI metric cards, the Plotly Score Comparison chart, and the Experience Track distribution.
2. **Resume Upload (`assets/screenshots/2_resume_upload.png`)**: Show the Job Description editor, the identified skills badges, and the PDF uploader.
3. **Candidate Ranking (`assets/screenshots/3_candidate_ranking.png`)**: Show the Top Tier Talent pedestal cards and the interactive tabular dataframe.
4. **Candidate Analysis (`assets/screenshots/4_candidate_analysis.png`)**: Highlight the overall rating circular progress, the Strengths/Gaps list, and the Explainable AI markdown report.
5. **Interview Generator (`assets/screenshots/5_interview_generator.png`)**: Capture the generated questions and the copy-to-clipboard widget.
6. **Learning Recommendations (`assets/screenshots/6_learning_recs.png`)**: Show the upskilling roadmap details and resource link cards.

---

## 🚀 Future Enhancements

* **Fine-Tuning Domain Embeddings**: Fine-tune Sentence Transformers on technical-specific document pairs to increase similarity sensitivity.
* **Enterprise ATS Integration**: Connect with Greenhouse, Workday, and Lever APIs for automatic candidate synchronization.
* **LLM-Based Resume Summarization**: Integrate secure, offline local models (e.g., Llama-3-8B) for automated candidate summaries.

---

## 👤 Author

* **Your Name** - *ML Engineer & Full Stack Developer*
* [LinkedIn](https://linkedin.com/in/yourusername) | [GitHub](https://github.com/yourusername)
