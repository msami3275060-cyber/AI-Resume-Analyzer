
from pypdf import PdfReader
import re
from collections import Counter
import math

# =====================================
# 1. EXTRACT TEXT FROM RESUME PDF
# =====================================

def extract_resume_text(pdf_file):

    reader = PdfReader(pdf_file)

    text = ""

    for page in reader.pages:
        text += page.extract_text() or ""

    return text

# =====================================
# 2. EXTRACT SKILLS
# =====================================

SKILLS = [
    "python", "java", "javascript", "html", "css",
    "bootstrap", "react", "node.js", "mongodb",
    "sql", "mysql", "machine learning",
    "artificial intelligence", "data analysis",
    "pandas", "numpy", "scikit-learn",
    "communication", "problem solving",
    "teamwork", "project management",
    "git", "github", "django", "flask"
]


def extract_skills(text):

    text = text.lower()

    found_skills = []

    for skill in SKILLS:

        pattern = r"(?<!\w)" + re.escape(skill) + r"(?!\w)"

        if re.search(pattern, text):
            found_skills.append(skill)

    return found_skills


def calculate_match(resume_text, job_description):

    if not resume_text.strip() or not job_description.strip():
        return 0

    # Convert text into lowercase words
    resume_words = re.findall(r"\b[a-zA-Z0-9+#.]+\b", resume_text.lower())
    job_words = re.findall(r"\b[a-zA-Z0-9+#.]+\b", job_description.lower())

    # Remove common English words
    stop_words = {
        "the", "is", "are", "a", "an", "and", "or",
        "to", "of", "in", "for", "with", "on", "as",
        "this", "that", "will", "be", "you", "your"
    }

    resume_words = [w for w in resume_words if w not in stop_words]
    job_words = [w for w in job_words if w not in stop_words]

    documents = [resume_words, job_words]

    # Term frequency
    counters = [Counter(doc) for doc in documents]

    # Unique vocabulary
    vocabulary = set(resume_words + job_words)

    if not vocabulary:
        return 0

    # Calculate TF-IDF vectors
    vectors = []

    for counter in counters:

        vector = []

        for word in vocabulary:

            tf = counter[word]

            document_frequency = sum(
                1 for doc in documents if word in doc
            )

            idf = math.log(
                (len(documents) + 1) / (document_frequency + 1)
            ) + 1

            vector.append(tf * idf)

        vectors.append(vector)

    # Calculate cosine similarity
    dot_product = sum(
        a * b for a, b in zip(vectors[0], vectors[1])
    )

    magnitude_a = math.sqrt(sum(x * x for x in vectors[0]))
    magnitude_b = math.sqrt(sum(x * x for x in vectors[1]))

    if magnitude_a == 0 or magnitude_b == 0:
        return 0

    similarity = dot_product / (magnitude_a * magnitude_b)

    return round(similarity * 100, 2)

# =====================================
# 4. FIND MISSING SKILLS
# =====================================

def find_missing_skills(resume_skills, job_skills):

    missing = []

    for skill in job_skills:

        if skill not in resume_skills:
            missing.append(skill)

    return missing


# =====================================
# 5. COMPLETE RESUME ANALYSIS
# =====================================

def analyze_resume(resume_text, job_description):

    resume_skills = extract_skills(resume_text)

    job_skills = extract_skills(job_description)

    missing_skills = find_missing_skills(
        resume_skills,
        job_skills
    )

    match_score = calculate_match(
        resume_text,
        job_description
    )

    return {
        "match_score": match_score,
        "resume_skills": resume_skills,
        "job_skills": job_skills,
        "missing_skills": missing_skills,
        "total_skills": len(resume_skills)
    }
