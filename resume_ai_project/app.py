# ============================================================
# app.py
# Main Flask Application — Entry point of the project
# Run this file to start the web server
# ============================================================

from flask import Flask, render_template, request, jsonify, redirect, url_for, flash
import os
import json

# Import our custom modules
from resume_parser import extract_text_from_bytes
from skill_extractor import extract_skills, get_missing_skills, get_matched_skills, recommend_skills
from model import compute_match_scores
from job_database import init_database, get_all_jobs, add_job, delete_job

# ── Flask App Setup ───────────────────────────────────────────
app = Flask(__name__)
app.secret_key = "resume_ai_secret_key_2024"  # Required for flash messages

# Folder to temporarily save uploaded resumes
UPLOAD_FOLDER = os.path.join(os.path.dirname(__file__), "uploads")
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Allowed file extensions
ALLOWED_EXTENSIONS = {'pdf'}


def allowed_file(filename):
    """Check if uploaded file has an allowed extension."""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


# ── Initialize Database on startup ───────────────────────────
with app.app_context():
    init_database()


# ============================================================
# ROUTE 1: Home Page — Resume Upload Form
# ============================================================
@app.route('/', methods=['GET'])
def index():
    """
    Render the main upload page where users submit their resume.
    """
    return render_template('index.html')


# ============================================================
# ROUTE 2: Analyze Resume — Core Processing
# ============================================================
@app.route('/analyze', methods=['POST'])
def analyze():
    """
    Handle resume upload and run the full analysis pipeline:
    1. Extract text from PDF
    2. Extract skills
    3. Compare with job database using TF-IDF
    4. Calculate missing skills and recommendations
    5. Send results to result.html
    """

    # --- Step 1: Validate uploaded file ---
    if 'resume' not in request.files:
        flash("No file uploaded. Please select a PDF resume.", "error")
        return redirect(url_for('index'))

    file = request.files['resume']

    if file.filename == '':
        flash("No file selected.", "error")
        return redirect(url_for('index'))

    if not allowed_file(file.filename):
        flash("Only PDF files are allowed.", "error")
        return redirect(url_for('index'))

    # --- Step 2: Read file bytes and extract text ---
    try:
        file_bytes = file.read()
        resume_text = extract_text_from_bytes(file_bytes)
    except Exception as e:
        flash(f"Error reading PDF: {str(e)}", "error")
        return redirect(url_for('index'))

    if not resume_text or len(resume_text.strip()) < 20:
        flash("Could not extract text from PDF. Please try a text-based PDF.", "error")
        return redirect(url_for('index'))

    # --- Step 3: Extract skills from resume ---
    found_skills = extract_skills(resume_text)

    # --- Step 4: Get all jobs from database ---
    jobs = get_all_jobs()

    if not jobs:
        flash("Job database is empty. Please add jobs first.", "error")
        return redirect(url_for('index'))

    # --- Step 5: Run TF-IDF matching ---
    job_results = compute_match_scores(resume_text, jobs)

    # --- Step 6: For each job, calculate missing & matched skills ---
    for job in job_results:
        job['matched_skills'] = get_matched_skills(found_skills, job['required_skills'])
        job['missing_skills'] = get_missing_skills(found_skills, job['required_skills'])

    # --- Step 7: Aggregate all missing skills & recommendations ---
    # Collect all missing skills across all jobs (deduplicated)
    all_missing = []
    seen = set()
    for job in job_results:
        for skill in job['missing_skills']:
            if skill.lower() not in seen:
                all_missing.append(skill)
                seen.add(skill.lower())

    recommended_skills = recommend_skills(all_missing, top_n=8)

    # --- Step 8: Candidate name from filename ---
    candidate_name = file.filename.replace('.pdf', '').replace('_', ' ').replace('-', ' ').title()

    # --- Step 9: Render results page ---
    return render_template(
        'result.html',
        candidate_name=candidate_name,
        resume_text=resume_text[:500] + "..." if len(resume_text) > 500 else resume_text,
        found_skills=found_skills,
        job_results=job_results,
        all_missing=all_missing[:12],
        recommended_skills=recommended_skills,
        total_jobs=len(jobs),
        top_match=job_results[0] if job_results else None
    )


# ============================================================
# ROUTE 3: Admin — View All Jobs
# ============================================================
@app.route('/admin', methods=['GET'])
def admin():
    """
    Admin panel to view and manage the job database.
    """
    jobs = get_all_jobs()
    return render_template('admin.html', jobs=jobs)


# ============================================================
# ROUTE 4: Admin — Add New Job
# ============================================================
@app.route('/admin/add', methods=['POST'])
def add_job_route():
    """
    Handle form submission to add a new job to the database.
    """
    company = request.form.get('company', '').strip()
    role = request.form.get('role', '').strip()
    description = request.form.get('description', '').strip()
    skills_input = request.form.get('required_skills', '').strip()

    if not all([company, role, description, skills_input]):
        flash("All fields are required.", "error")
        return redirect(url_for('admin'))

    # Parse skills: comma-separated
    skills_list = [s.strip() for s in skills_input.split(',') if s.strip()]

    add_job(company, role, description, skills_list)
    flash(f"Job '{role}' at {company} added successfully!", "success")
    return redirect(url_for('admin'))


# ============================================================
# ROUTE 5: Admin — Delete Job
# ============================================================
@app.route('/admin/delete/<int:job_id>', methods=['POST'])
def delete_job_route(job_id):
    """
    Delete a job from the database.
    """
    delete_job(job_id)
    flash("Job deleted successfully.", "success")
    return redirect(url_for('admin'))


# ============================================================
# ROUTE 6: API — Get all jobs (JSON)
# ============================================================
@app.route('/api/jobs', methods=['GET'])
def api_get_jobs():
    """
    REST API endpoint to get all jobs as JSON.
    """
    jobs = get_all_jobs()
    return jsonify({"status": "success", "count": len(jobs), "jobs": jobs})


# ============================================================
# ROUTE 7: API — Analyze resume via JSON (for Postman/API testing)
# ============================================================
@app.route('/api/analyze', methods=['POST'])
def api_analyze():
    """
    API endpoint for resume analysis.
    Accepts PDF file upload, returns JSON results.
    """
    if 'resume' not in request.files:
        return jsonify({"error": "No resume file provided"}), 400

    file = request.files['resume']
    file_bytes = file.read()
    resume_text = extract_text_from_bytes(file_bytes)
    found_skills = extract_skills(resume_text)
    jobs = get_all_jobs()
    job_results = compute_match_scores(resume_text, jobs)

    for job in job_results:
        job['matched_skills'] = get_matched_skills(found_skills, job['required_skills'])
        job['missing_skills'] = get_missing_skills(found_skills, job['required_skills'])

    all_missing = list({s for job in job_results for s in job['missing_skills']})
    recommended = recommend_skills(all_missing)

    return jsonify({
        "found_skills": found_skills,
        "top_matches": job_results[:5],
        "recommended_skills": recommended
    })


# ============================================================
# Run the Flask development server
# ============================================================
if __name__ == '__main__':
    print("=" * 50)
    print("  AI Resume Screening System")
    print("  Running at: http://127.0.0.1:5000")
    print("=" * 50)
    app.run(debug=True, host='0.0.0.0', port=5000)
