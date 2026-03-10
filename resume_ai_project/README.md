# 🤖 AI Resume Screening & Skill Recommendation System

A complete end-to-end AI/ML web application that analyzes resumes,
compares them with job roles using TF-IDF + Cosine Similarity,
and recommends missing skills to learn.

---

## 📁 Project Structure

```
resume_ai_project/
├── app.py                  ← Main Flask app (run this)
├── model.py                ← TF-IDF + Cosine Similarity engine
├── resume_parser.py        ← PDF text extraction
├── skill_extractor.py      ← NLP skill detection
├── job_database.py         ← SQLite database operations
├── database.db             ← Auto-created SQLite database
├── requirements.txt        ← Python dependencies
├── README.md               ← This file
├── uploads/                ← Temp folder for uploaded PDFs
├── templates/
│   ├── index.html          ← Upload page
│   ├── result.html         ← Results page
│   └── admin.html          ← Admin panel
└── static/
    ├── style.css           ← All CSS styles
    └── script.js           ← Frontend JavaScript
```

---

## ⚙️ Setup Instructions (Step by Step)

### Step 1 — Make sure Python is installed
```bash
python --version
# Should show Python 3.8 or higher
```

### Step 2 — Open the project folder in VS Code
```
File → Open Folder → Select "resume_ai_project"
```

### Step 3 — Open Terminal in VS Code
```
Terminal → New Terminal  (or press Ctrl + `)
```

### Step 4 — Create a virtual environment
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Mac / Linux
python3 -m venv venv
source venv/bin/activate
```

You should see `(venv)` at the start of your terminal line.

### Step 5 — Install all dependencies
```bash
pip install -r requirements.txt
```

This will install:
- Flask (web framework)
- scikit-learn (TF-IDF + Cosine Similarity)
- NLTK (text preprocessing)
- PyPDF2 + pdfminer (PDF reading)
- pandas, numpy

### Step 6 — Run the application
```bash
python app.py
```

You will see:
```
==================================================
  AI Resume Screening System
  Running at: http://127.0.0.1:5000
==================================================
```

### Step 7 — Open in browser
Go to: **http://127.0.0.1:5000**

---

## 🚀 How to Use

### 1. Upload Resume
- Go to home page
- Drag & drop your PDF resume OR click to browse
- Click "Analyze My Resume"

### 2. View Results
- Match Score for each company (%)
- Skills found in your resume
- Missing skills per job
- Recommended skills to learn
- Click any company row to expand details

### 3. Admin Panel
- Go to http://127.0.0.1:5000/admin
- Add new companies and job roles
- Delete existing jobs
- All changes are saved to SQLite database

---

## 📊 Example Output

```
=== Analysis Results ===

Skills Found in Resume:
  Python, SQL, Machine Learning, Git, Pandas, NumPy

Top Job Matches:
  🥇 Microsoft — ML Engineer         → 78.5%
  🥈 Google   — Data Analyst         → 62.1%
  🥉 Flipkart  — Data Scientist      → 58.3%
  #4 Amazon   — Software Developer   → 34.7%

Missing Skills (Microsoft):
  PyTorch, Azure, MLOps, Deep Learning

Recommended Skills to Learn:
  Azure, Docker, MLOps, PyTorch, Kubernetes, REST API
```

---

## 🧠 How the AI Works

### Step 1 — PDF Text Extraction
- PyPDF2 reads the PDF and extracts all text
- pdfminer is used as fallback for better accuracy

### Step 2 — Skill Extraction
- Text is scanned against a database of 60+ tech skills
- Uses regex pattern matching (whole word, case-insensitive)

### Step 3 — TF-IDF Vectorization
- Resume text + job descriptions are converted into numerical vectors
- TF-IDF = Term Frequency × Inverse Document Frequency
- Words important to a document get higher weight

### Step 4 — Cosine Similarity
- Measures the angle between resume vector and each job vector
- Score of 1.0 = identical, 0.0 = completely different
- Final score = 60% TF-IDF similarity + 40% skill overlap bonus

### Step 5 — Missing Skills & Recommendations
- Required Skills − Resume Skills = Missing Skills
- High-priority missing skills are recommended to learn

---

## 🌐 API Endpoints

| Method | Route | Description |
|--------|-------|-------------|
| GET | / | Home page |
| POST | /analyze | Analyze uploaded resume |
| GET | /admin | Admin panel |
| POST | /admin/add | Add new job |
| POST | /admin/delete/&lt;id&gt; | Delete job |
| GET | /api/jobs | Get all jobs as JSON |
| POST | /api/analyze | Analyze resume via API |

---

## 🔧 Troubleshooting

**"No module named flask"**
→ Make sure virtual environment is active: `venv\Scripts\activate`

**"Could not extract text from PDF"**
→ Use a text-based PDF (not a scanned image PDF)

**Port already in use**
→ Change port in app.py: `app.run(port=5001)`

**NLTK download errors**
→ Run: `python -c "import nltk; nltk.download('all')"`

---

## 📦 Tech Stack

| Layer | Technology |
|-------|------------|
| Backend | Python, Flask |
| ML/NLP | Scikit-learn, TF-IDF, NLTK |
| PDF Parsing | PyPDF2, pdfminer.six |
| Database | SQLite |
| Frontend | HTML, CSS, JavaScript |
| Styling | Custom CSS (dark theme) |
