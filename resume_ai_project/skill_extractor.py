# ============================================================
# skill_extractor.py
# Extracts technical skills from resume text using keyword matching
# ============================================================

import re
import nltk

# Download required NLTK data (only needed once)
try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt', quiet=True)

try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords', quiet=True)


# ============================================================
# MASTER SKILL LIST
# This is the database of all skills we look for in resumes
# Add more skills here as needed
# ============================================================

SKILLS_DATABASE = [
    # Programming Languages
    "Python", "Java", "JavaScript", "TypeScript", "C", "C++", "C#",
    "Go", "Rust", "Swift", "Kotlin", "PHP", "Ruby", "Scala", "R",
    "MATLAB", "Perl", "Bash", "Shell", "PowerShell",

    # Web Frontend
    "HTML", "CSS", "React", "Angular", "Vue", "Bootstrap",
    "Tailwind", "jQuery", "SASS", "LESS", "Redux", "Next.js",
    "Gatsby", "Webpack", "Vite",

    # Web Backend
    "Node.js", "Express", "Flask", "Django", "FastAPI", "Spring Boot",
    "Laravel", "Ruby on Rails", "ASP.NET", "Gin", "REST API",
    "GraphQL", "Microservices",

    # Databases
    "SQL", "MySQL", "PostgreSQL", "SQLite", "MongoDB", "Redis",
    "Cassandra", "Oracle", "Firebase", "DynamoDB", "Elasticsearch",
    "BigQuery", "Snowflake",

    # Data Science / ML / AI
    "Machine Learning", "Deep Learning", "NLP", "Computer Vision",
    "TensorFlow", "PyTorch", "Keras", "Scikit-learn", "OpenCV",
    "Pandas", "NumPy", "Matplotlib", "Seaborn", "Plotly",
    "XGBoost", "LightGBM", "Hugging Face", "BERT", "GPT",
    "Statistics", "Data Analysis", "Data Visualization",
    "Feature Engineering", "Model Deployment", "MLOps",
    "Reinforcement Learning", "Transfer Learning",

    # Data Engineering
    "Spark", "Kafka", "Hadoop", "Airflow", "ETL", "Hive",
    "Flink", "Databricks", "dbt", "Tableau", "Power BI", "Excel",

    # DevOps / Cloud
    "Docker", "Kubernetes", "AWS", "Azure", "GCP", "CI/CD",
    "Jenkins", "GitHub Actions", "Terraform", "Ansible",
    "Linux", "Git", "GitHub", "GitLab", "BitBucket",
    "Nginx", "Apache",

    # Mobile
    "Android", "iOS", "React Native", "Flutter", "Xcode",
    "SwiftUI", "UIKit",

    # Other
    "DSA", "Data Structures", "Algorithms", "System Design",
    "OOP", "Agile", "Scrum", "JIRA", "Figma", "Postman",
    "Selenium", "Pytest", "Unit Testing", "API Testing",
    "Blockchain", "Solidity", "Unity", "Unreal Engine",
]


def extract_skills(resume_text):
    """
    Extract skills from resume text by matching against SKILLS_DATABASE.

    Args:
        resume_text (str): Raw text extracted from resume

    Returns:
        list: List of skills found in the resume
    """
    if not resume_text:
        return []

    found_skills = []
    # Convert resume to uppercase for case-insensitive matching
    text_upper = resume_text.upper()

    for skill in SKILLS_DATABASE:
        # Create pattern that matches whole word only (not partial)
        # e.g., "C" should not match "C++" or "CI/CD" accidentally
        pattern = r'\b' + re.escape(skill.upper()) + r'\b'
        if re.search(pattern, text_upper):
            if skill not in found_skills:
                found_skills.append(skill)

    return found_skills


def get_missing_skills(resume_skills, required_skills):
    """
    Find which required skills are missing from the resume.

    Args:
        resume_skills (list): Skills found in resume
        required_skills (list): Skills required for a job role

    Returns:
        list: Skills that are required but missing from resume
    """
    resume_upper = [s.lower() for s in resume_skills]
    missing = []

    for skill in required_skills:
        if skill.lower() not in resume_upper:
            missing.append(skill)

    return missing


def get_matched_skills(resume_skills, required_skills):
    """
    Find which required skills ARE present in the resume.

    Args:
        resume_skills (list): Skills found in resume
        required_skills (list): Skills required for a job role

    Returns:
        list: Skills that match between resume and job requirement
    """
    resume_upper = [s.lower() for s in resume_skills]
    matched = []

    for skill in required_skills:
        if skill.lower() in resume_upper:
            matched.append(skill)

    return matched


def recommend_skills(missing_skills, top_n=6):
    """
    Recommend top N skills to learn from the missing skills list.
    In a real system, this could use ML to prioritize high-demand skills.

    Args:
        missing_skills (list): Skills missing from resume
        top_n (int): Number of skills to recommend

    Returns:
        list: Top skills recommended to learn
    """
    # Priority weights — higher = more important to learn
    priority_skills = [
        "Docker", "Kubernetes", "AWS", "Azure", "Machine Learning",
        "Python", "SQL", "React", "Node.js", "TensorFlow", "Git",
        "REST API", "GraphQL", "CI/CD", "Spring Boot", "DSA"
    ]

    # Sort missing skills: priority ones come first
    prioritized = []
    others = []

    for skill in missing_skills:
        if skill in priority_skills:
            prioritized.append(skill)
        else:
            others.append(skill)

    recommended = prioritized + others
    return recommended[:top_n]
