import requests

# Test Bench: 2 Scenarios
test_cases = [
    {
        "name": "Match Candidate",
        "jd": "Senior Python Developer with FastAPI expertise.",
        "text": "Expert in Python 3.12, 5 years experience with FastAPI and SQLAlchemy. Worked on 10+ AI projects.",
        "expected": "Invite"
    },
    {
        "name": "No-Match Candidate",
        "jd": "Senior Python Developer.",
        "text": "Professional Chef with 10 years experience in Italian cuisine. No coding knowledge.",
        "expected": "Reject"
    }
]

print("🔍 EVALUATING GEMMA 4 RECRUITMENT LOGIC...\n")

for test in test_cases:
    payload = {"job_description": test["jd"], "resume_text": test["text"]}
    response = requests.post("http://127.0.0.1:8000/analyze-resume", json=payload)
    
    if response.status_code == 200:
        res = response.json()["data"]
        actual_decision = "Invite" if res["score"] >= 70 else "Reject"
        
        status = "✅ PASSED" if actual_decision == test["expected"] else "❌ FAILED"
        print(f"Candidate: {test['name']} | AI Score: {res['score']} | Expected: {test['expected']} | Result: {status}")
    else:
        print(f"Error testing {test['name']}")