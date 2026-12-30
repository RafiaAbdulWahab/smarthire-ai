from fastapi import FastAPI, Depends, HTTPException
import os, base64, json, time
from dotenv import load_dotenv
from google import genai
from google.genai import types
from sqlalchemy.orm import Session
import database
from schemas import ResumeCheck
from actions import send_interview_invitation, send_rejection_notice

load_dotenv()
database.Base.metadata.create_all(bind=database.engine)
app = FastAPI()

api_key = os.environ.get("GEMINI_API_KEY") or os.environ.get("GOOGLE_API_KEY")
client = genai.Client(api_key=api_key)

# Primary (Gemma 4) -> Production Fallback (Gemini Flash / Hydrogen)
MODEL_CHAIN = [
    "gemma-4-31b-it",
    "gemma-4-26b-a4b-it",
    "gemini-3.8-flash",
    "gemini-4-hydrogen"
]

def get_db():
    db = database.SessionLocal()
    try: yield db
    finally: db.close()

@app.post("/analyze-resume")
def analyze_resume(data: ResumeCheck, db: Session = Depends(get_db)):
    print("\n--- [NEW REQUEST]: Processing Resume ---")

    if not data.resume_text or not data.resume_text.strip():
        raise HTTPException(
            status_code=400,
            detail="Resume text khali hai. Agar ye scanned PDF hai to isay PNG/JPG image bana kar upload karo."
        )

    prompt = (
        "You are a Senior AI Recruiter. Analyze this resume for the JD provided.\n"
        "Return ONLY a JSON object with exact keys:\n"
        "candidate_name, candidate_email, score (integer 0-100), reasoning, decision ('Invite' or 'Reject'), client_summary, email_draft.\n"
        "Rule for email_draft: Write a polite, professional interview invitation if score >= 70, otherwise write a polite rejection email."
    )

    # Multimodal payload setup
    if data.resume_text.startswith("data:image"):
        header, encoded = data.resume_text.split(",", 1)
        mime_type = header.split(";")[0].split(":")[1] if ";" in header else "image/jpeg"
        image_bytes = base64.b64decode(encoded)
        image_part = types.Part.from_bytes(data=image_bytes, mime_type=mime_type)
        contents = [prompt, f"JD: {data.job_description}", image_part]
    else:
        contents = [prompt, f"JD: {data.job_description}", f"Resume: {data.resume_text}"]

    # --- RESILIENCE LOOP: Model Fallback ---
    response = None
    last_error = None

    for model_name in MODEL_CHAIN:
        try:
            print(f"🤖 Trying model: {model_name}...")
            response = client.models.generate_content(
                model=model_name,
                contents=contents,
                config=types.GenerateContentConfig(
                    response_mime_type="application/json"
                )
            )
            print(f"✅ Response received from: {model_name}")
            break
        except Exception as e:
            last_error = str(e)
            print(f"⚠️ {model_name} failed ({last_error[:80]}...). Trying fallback...")
            time.sleep(1)

    if not response or not response.text:
        raise HTTPException(status_code=503, detail=f"All models unavailable. Last error: {last_error}")

    try:
        # Clean markdown fences just in case model adds them
        raw_text = response.text.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
        ai_data = json.loads(raw_text)

        score = int(ai_data.get("score", 0))
        name = ai_data.get("candidate_name", "Unknown")
        email = ai_data.get("candidate_email", "N/A")
        draft = ai_data.get("email_draft", "No draft generated.")

        # --- MAKER-CHECKER + HUMAN-IN-THE-LOOP ---
        # Ab auto-send nahi hoga; System of Record mein 'Pending Approval' save hoga
        new_cand = database.Candidate(
            candidate_name=name,
            candidate_email=email,
            score=score,
            reasoning=ai_data.get("reasoning", ""),
            email_status="Pending Approval",
            email_draft=draft
        )
        db.add(new_cand)
        db.commit()
        db.refresh(new_cand)

        print(f"📝 [SYSTEM OF RECORD]: Draft saved for {name} (Score: {score}) -> Pending Approval")
        return {"status": "Success", "data": ai_data}

    except Exception as e:
        print(f"❌ [PARSING/DB ERROR]: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/candidates/{id}/approve")
def approve_and_send(id: int, db: Session = Depends(get_db)):
    cand = db.query(database.Candidate).filter(database.Candidate.id == id).first()
    if not cand:
        raise HTTPException(status_code=404, detail="Candidate not found")
    if cand.email_status == "Sent":
        return {"msg": "Email already sent."}

    # Checker Execution after Human Approval
    if cand.score >= 70:
        action_status = send_interview_invitation(cand.candidate_name, cand.candidate_email or "N/A")
    else:
        action_status = send_rejection_notice(cand.candidate_name, cand.candidate_email or "N/A")

    cand.email_status = "Sent"
    db.commit()
    print(f"⚡ [HUMAN APPROVED]: {action_status}")
    return {"status": "Sent", "detail": action_status}

@app.get("/candidates")
def get_all_candidates(db: Session = Depends(get_db)):
    return {"candidates": db.query(database.Candidate).all()}

@app.delete("/candidates/{id}")
def delete_cand(id: int, db: Session = Depends(get_db)):
    cand = db.query(database.Candidate).filter(database.Candidate.id == id).first()
    if cand:
        db.delete(cand)
        db.commit()
    return {"msg": "Deleted"}