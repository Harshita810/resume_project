# ============================================================
# model.py
# Core ML engine: TF-IDF Vectorization + Cosine Similarity
# Compares resume text against job descriptions
# ============================================================

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np
import re

# Try to import NLTK for better text preprocessing
try:
    import nltk
    from nltk.corpus import stopwords
    from nltk.stem import PorterStemmer
    nltk.download('stopwords', quiet=True)
    nltk.download('punkt', quiet=True)
    NLTK_AVAILABLE = True
    STOP_WORDS = set(stopwords.words('english'))
    stemmer = PorterStemmer()
except Exception:
    NLTK_AVAILABLE = False
    STOP_WORDS = set()


def preprocess_text(text):
    """
    Clean and preprocess text before vectorization.
    Steps: lowercase → remove special chars → remove stopwords → stemming

    Args:
        text (str): Raw text

    Returns:
        str: Cleaned and preprocessed text
    """
    if not text:
        return ""

    # Lowercase
    text = text.lower()

    # Remove special characters but keep spaces
    text = re.sub(r'[^a-zA-Z0-9\s\+\#]', ' ', text)

    # Remove extra whitespace
    text = re.sub(r'\s+', ' ', text).strip()

    if NLTK_AVAILABLE:
        # Tokenize
        tokens = text.split()

        # Remove stopwords and apply stemming
        tokens = [
            stemmer.stem(word)
            for word in tokens
            if word not in STOP_WORDS and len(word) > 1
        ]

        text = ' '.join(tokens)

    return text


def compute_match_scores(resume_text, jobs):
    """
    Main matching function.
    Computes TF-IDF cosine similarity between resume and each job.

    How it works:
    1. We combine resume text + skills into one document
    2. We combine job description + required skills into another document
    3. TF-IDF converts both to numerical vectors
    4. Cosine similarity measures how similar the vectors are (0 to 1)
    5. We multiply by 100 to get a percentage score

    Args:
        resume_text (str): Full extracted text from resume
        jobs (list): List of job dicts from database

    Returns:
        list: Jobs with match scores, sorted by score (highest first)
    """
    if not resume_text or not jobs:
        return []

    # Preprocess resume text
    processed_resume = preprocess_text(resume_text)

    # Build documents list: [resume, job1, job2, job3, ...]
    documents = [processed_resume]

    for job in jobs:
        # Combine job description + required skills into one text block
        skills_text = ' '.join(job.get('required_skills', []))
        job_doc = f"{job.get('description', '')} {skills_text}"
        job_doc = preprocess_text(job_doc)
        documents.append(job_doc)

    # ── TF-IDF Vectorization ──────────────────────────────────
    # TF-IDF = Term Frequency × Inverse Document Frequency
    # It gives higher weight to words that are important in a document
    # but not too common across all documents
    vectorizer = TfidfVectorizer(
        max_features=5000,       # Use top 5000 most important words
        ngram_range=(1, 2),      # Consider single words AND two-word phrases
        min_df=1,                # Minimum document frequency
        sublinear_tf=True        # Apply log to term frequency (better scaling)
    )

    # Fit and transform all documents into TF-IDF matrix
    tfidf_matrix = vectorizer.fit_transform(documents)

    # Resume vector is the first row (index 0)
    resume_vector = tfidf_matrix[0]

    # Job vectors are rows 1 onwards
    job_vectors = tfidf_matrix[1:]

    # ── Cosine Similarity ─────────────────────────────────────
    # Cosine similarity measures the angle between two vectors
    # 1.0 = identical, 0.0 = completely different
    similarities = cosine_similarity(resume_vector, job_vectors)[0]

    # Attach scores to jobs
    results = []
    for i, job in enumerate(jobs):
        score = round(float(similarities[i]) * 100, 1)

        # Skill-based bonus: add extra points for direct skill matches
        # This ensures skill keywords are heavily weighted
        skill_bonus = compute_skill_bonus(resume_text, job.get('required_skills', []))
        final_score = min(100, round((score * 0.6) + (skill_bonus * 0.4), 1))

        result = dict(job)
        result['match_score'] = final_score
        result['tfidf_score'] = score
        result['skill_bonus'] = skill_bonus
        results.append(result)

    # Sort by final match score, highest first
    results.sort(key=lambda x: x['match_score'], reverse=True)
    return results


def compute_skill_bonus(resume_text, required_skills):
    """
    Calculate a skill-overlap bonus score (0-100).
    This ensures exact skill keyword matches boost the final score.

    Args:
        resume_text (str): Resume text
        required_skills (list): Required skills for the job

    Returns:
        float: Skill overlap percentage (0 to 100)
    """
    if not required_skills:
        return 0

    resume_upper = resume_text.upper()
    matched = 0

    for skill in required_skills:
        pattern = r'\b' + re.escape(skill.upper()) + r'\b'
        if re.search(pattern, resume_upper):
            matched += 1

    return round((matched / len(required_skills)) * 100, 1)
