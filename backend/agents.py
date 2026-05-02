def analyze_resume(db):
    docs = db.similarity_search("skills experience projects", k=3)
    return " ".join([doc.page_content for doc in docs])


def analyze_jd(jd_text):
    return jd_text


def compute_score(resume_text, jd_text):
    resume_words = set(resume_text.lower().split())
    jd_words = set(jd_text.lower().split())

    match = resume_words.intersection(jd_words)

    score = (len(match) / len(jd_words)) * 100 if jd_words else 0

    return round(score, 2)


def generate_suggestions(res_analysis, jd_analysis):
    return "Add more relevant skills, quantify achievements, and tailor your resume to match the job description."