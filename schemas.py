from pydantic import BaseModel
from typing import List

# Ab humein candidate_name bhejne ki zaroorat nahi, AI khud nikaalega
class ResumeCheck(BaseModel):
    job_description: str
    resume_text: str

# AI jo JSON wapis bhejega wo ab itna detail mein hoga
class AnalysisResult(BaseModel):
    candidate_name: str # AI khud extract karega
    candidate_email: str # AI khud extract karega
    score: int
    reasoning: str
    decision: str # "Success" ya "Rejection"
    client_summary: str # Client/Company ke liye short note