# actions.py

def send_interview_invitation(candidate_name: str, email: str):
    """
    Simulates sending an interview invitation email.
    Use this tool when a candidate's score is 70 or above.
    """
    print(f"\n[ACTION] Sending Interview Invitation to: {candidate_name} ({email})")
    return f"Success: Invitation email drafted for {candidate_name}."

def send_rejection_notice(candidate_name: str, email: str):
    """
    Simulates sending a rejection email.
    Use this tool when a candidate's score is below 70.
    """
    print(f"\n[ACTION] Sending Rejection Notice to: {candidate_name} ({email})")
    return f"Success: Rejection notice logged for {candidate_name}."

# Dictionary for mapping tool names to functions
available_tools = {
    "send_interview_invitation": send_interview_invitation,
    "send_rejection_notice": send_rejection_notice
}