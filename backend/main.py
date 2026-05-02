import shutil
from fastapi import FastAPI, UploadFile, File, Form
from fastapi.middleware.cors import CORSMiddleware

from rag_utils import process_pdf

# ✅ UPDATED IMPORT
from langchain_huggingface import HuggingFaceEmbeddings

from sklearn.metrics.pairwise import cosine_similarity
from transformers import pipeline

app = FastAPI()

# ✅ CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ✅ GLOBALS
resume_db = None
resume_text = ""

# ✅ EMBEDDINGS (FAST)
embeddings = HuggingFaceEmbeddings(
    model_name="sentence-transformers/paraphrase-MiniLM-L3-v2"
)

# ✅ AI MODEL
generator = pipeline("text-generation", model="gpt2")


# ---------------- AI FUNCTIONS ---------------- #

def get_match_score(resume_text, jd_text):
    vec1 = embeddings.embed_query(resume_text)
    vec2 = embeddings.embed_query(jd_text)

    score = cosine_similarity([vec1], [vec2])[0][0]
    return round(score * 100, 2)


def generate_ai_feedback(resume_text, jd_text):
    prompt = f"""
You are a professional career advisor.

Write a COMPLETE structured answer.

Match Analysis:
Explain briefly how well the resume matches the job.

Missing Skills:
List at least 3 missing skills.

Improvements:
Give at least 2 actionable improvements.

Final Advice:
Give a short final recommendation.

Resume:
{resume_text[:800]}

Job Description:
{jd_text[:800]}
"""

    result = generator(
        prompt,
        max_length=400,
        min_length=200,
        temperature=0.7,
        top_p=0.9,
        repetition_penalty=1.2,
        do_sample=True,
        num_return_sequences=1
    )

    text = result[0]["generated_text"]

    # 🔥 Remove prompt echo (important)
    if prompt in text:
        text = text.replace(prompt, "")

    # 🔥 Validate structure
    if "Match Analysis:" not in text:
        return "⚠️ AI could not generate proper response. Try again."

    # 🔥 Clean excessive junk after final section
    if "Final Advice:" in text:
        parts = text.split("Final Advice:")
        if len(parts) > 1:
            text = parts[0] + "Final Advice:\n" + parts[1].split("\n")[0]

    return text.strip()


# ---------------- ROUTES ---------------- #

@app.get("/")
def home():
    return {"message": "AI Career Copilot Backend Running 🚀"}


@app.post("/upload/")
async def upload_resume(file: UploadFile = File(...)):
    global resume_db, resume_text

    file_path = f"temp_{file.filename}"

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    resume_db, resume_text = process_pdf(file_path)

    return {"message": "Resume processed successfully"}


@app.post("/analyze/")
async def analyze(jd_text: str = Form(...)):
    global resume_db, resume_text

    if resume_db is None:
        return {"error": "Upload resume first"}

    score = get_match_score(resume_text, jd_text)
    suggestions = generate_ai_feedback(resume_text, jd_text)

    return {
        "match_score": score,
        "suggestions": suggestions
    }