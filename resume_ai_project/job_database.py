# ============================================================
# job_database.py
# Handles SQLite database creation and job data operations
# ============================================================

import sqlite3
import os

# Path to the SQLite database file
DB_PATH = os.path.join(os.path.dirname(__file__), "database.db")


def get_connection():
    """
    Create and return a SQLite database connection.

    Returns:
        sqlite3.Connection: Database connection object
    """
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # Allows accessing columns by name
    return conn


def init_database():
    """
    Initialize the database — create tables and insert sample job data.
    Called once when the app starts.
    """
    conn = get_connection()
    cursor = conn.cursor()

    # Create jobs table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS jobs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            company TEXT NOT NULL,
            role TEXT NOT NULL,
            description TEXT NOT NULL,
            required_skills TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Only insert sample data if table is empty
    cursor.execute("SELECT COUNT(*) FROM jobs")
    count = cursor.fetchone()[0]

    if count == 0:
        sample_jobs = [
            (
                "Google",
                "Data Analyst",
                "Analyze large datasets to generate insights. Build dashboards and reports. "
                "Work with cross-functional teams to solve business problems using data.",
                "Python,SQL,Excel,Tableau,Statistics,BigQuery,Data Visualization,Pandas"
            ),
            (
                "Amazon",
                "Software Developer",
                "Design and develop scalable backend services. Build RESTful APIs. "
                "Write clean, well-tested code. Participate in code reviews and system design.",
                "Java,DSA,Git,Spring Boot,REST API,Docker,Microservices,SQL"
            ),
            (
                "Microsoft",
                "ML Engineer",
                "Build and deploy machine learning models. Work on NLP and computer vision projects. "
                "Optimize ML pipelines. Collaborate with data scientists and engineers.",
                "Python,Machine Learning,TensorFlow,PyTorch,Azure,MLOps,Statistics,Deep Learning"
            ),
            (
                "Meta",
                "Frontend Engineer",
                "Build user interfaces for billions of users. Optimize web performance. "
                "Work with React and modern JavaScript. Implement accessible UI components.",
                "React,JavaScript,TypeScript,CSS,HTML,GraphQL,Redux,Performance Optimization"
            ),
            (
                "Netflix",
                "Data Engineer",
                "Build and maintain data pipelines. Work with petabyte-scale data. "
                "Develop ETL processes. Ensure data quality and reliability.",
                "Spark,Kafka,Python,SQL,Airflow,Scala,AWS,ETL,BigQuery"
            ),
            (
                "Apple",
                "iOS Developer",
                "Develop iOS applications for iPhone and iPad. Write clean Swift code. "
                "Work with UIKit and SwiftUI. Optimize app performance and memory usage.",
                "Swift,iOS,Xcode,SwiftUI,UIKit,REST API,Git,Objective-C"
            ),
            (
                "Uber",
                "Backend Engineer",
                "Build high-performance backend systems. Design microservices architecture. "
                "Work with distributed systems. Ensure 99.9% uptime of critical services.",
                "Go,Python,Microservices,Kafka,PostgreSQL,Redis,Docker,Kubernetes"
            ),
            (
                "Infosys",
                "Full Stack Developer",
                "Develop end-to-end web applications. Work on both frontend and backend. "
                "Integrate APIs and databases. Participate in agile development.",
                "Python,JavaScript,React,Node.js,SQL,Git,REST API,HTML,CSS"
            ),
            (
                "TCS",
                "Python Developer",
                "Develop Python-based applications and automation scripts. "
                "Work with Flask or Django frameworks. Write unit tests and documentation.",
                "Python,Flask,Django,SQL,Git,REST API,Docker,Linux"
            ),
            (
                "Flipkart",
                "Data Scientist",
                "Build recommendation systems and predictive models. "
                "Analyze user behavior data. Deploy ML models at scale.",
                "Python,Machine Learning,Deep Learning,SQL,Scikit-learn,TensorFlow,Pandas,Statistics"
            ),
            (
                "Razorpay",
                "DevOps Engineer",
                "Manage CI/CD pipelines. Maintain cloud infrastructure. "
                "Monitor system health. Automate deployment processes.",
                "Docker,Kubernetes,AWS,CI/CD,Jenkins,Terraform,Linux,Python,Git"
            ),
            (
                "Swiggy",
                "Android Developer",
                "Build Android applications used by millions of users daily. "
                "Write Kotlin code. Optimize app performance and battery usage.",
                "Android,Kotlin,Java,REST API,Git,SQL,Firebase,DSA"
            ),
        ]

        cursor.executemany(
            "INSERT INTO jobs (company, role, description, required_skills) VALUES (?, ?, ?, ?)",
            sample_jobs
        )
        print(f"[DB] Inserted {len(sample_jobs)} sample jobs.")

    conn.commit()
    conn.close()
    print("[DB] Database initialized successfully.")


def get_all_jobs():
    """
    Fetch all job records from the database.

    Returns:
        list: List of job dictionaries
    """
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM jobs ORDER BY company")
    rows = cursor.fetchall()
    conn.close()

    # Convert Row objects to regular dicts
    jobs = []
    for row in rows:
        job = dict(row)
        # Convert comma-separated skills string back to list
        job['required_skills'] = [s.strip() for s in job['required_skills'].split(',')]
        jobs.append(job)

    return jobs


def add_job(company, role, description, required_skills):
    """
    Add a new job to the database.

    Args:
        company (str): Company name
        role (str): Job role/title
        description (str): Job description text
        required_skills (list or str): Required skills

    Returns:
        int: ID of the newly inserted job
    """
    conn = get_connection()
    cursor = conn.cursor()

    # Convert list to comma-separated string if needed
    if isinstance(required_skills, list):
        required_skills = ','.join(required_skills)

    cursor.execute(
        "INSERT INTO jobs (company, role, description, required_skills) VALUES (?, ?, ?, ?)",
        (company, role, description, required_skills)
    )
    job_id = cursor.lastrowid
    conn.commit()
    conn.close()
    return job_id


def delete_job(job_id):
    """
    Delete a job from the database by ID.

    Args:
        job_id (int): ID of the job to delete
    """
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM jobs WHERE id = ?", (job_id,))
    conn.commit()
    conn.close()
