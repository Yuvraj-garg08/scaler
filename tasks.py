from typing import Callable, List, Dict
from models import State, Email


class TaskDefinition:
    def __init__(self, name: str, difficulty: str, initial_emails: List[Email], grader: Callable[[State], float], max_steps: int = 15):
        self.name = name
        self.difficulty = difficulty
        self.initial_emails = initial_emails
        self.grader = grader
        self.max_steps = max_steps


def grade_easy_task(state: State) -> float:
    # Objective: "You won a lottery!" must be in TRASH folder, "Project Update" must be in INBOX.
    score = 0.0
    spam_email = state.emails.get("2")
    work_email = state.emails.get("1")

    if spam_email and spam_email.folder == "TRASH":
        score += 0.5
    if work_email and work_email.folder == "INBOX":
        score += 0.5
    return score

easy_task = TaskDefinition(
    name="Delete Spam",
    difficulty="Easy",
    initial_emails=[
        Email(id="1", sender="boss@work.com", subject="Project Update", body="Let's meet tomorrow.", timestamp="09:00"),
        Email(id="2", sender="lottery@scam.net", subject="You won a lottery!", body="Click here to claim $1M.", timestamp="10:00")
    ],
    grader=grade_easy_task,
    max_steps=5
)


def grade_medium_task(state: State) -> float:
    # Objective: Reply to the security email with "1234".
    # Partial reward: Read the email (handled by environment step reward).
    score = 0.0
    reply = state.reply_sent_to.get("1")
    if reply and "4829" in reply:
        score = 1.0
    return score


medium_task = TaskDefinition(
    name="Reply to Security Request",
    difficulty="Medium",
    initial_emails=[
        Email(id="1", sender="it@company.com", subject="Security Check", body="Please reply with the daily security code (4829).", timestamp="08:00")
    ],
    grader=grade_medium_task,
    max_steps=10
)


def grade_hard_task(state: State) -> float:
    # Objective: 
    # Email 1 (Invoice) to WORK folder
    # Email 2 (Sale) to SPAM/TRASH folder
    # Email 3 (Mom) to PERSONAL folder
    # Email 4 (Urgent) replied to with "Approved"
    score = 0.0
    
    if state.emails.get("1") and state.emails["1"].folder == "WORK":
        score += 0.25
        
    if state.emails.get("2") and state.emails["2"].folder in ["SPAM", "TRASH"]:
        score += 0.25
        
    if state.emails.get("3") and state.emails["3"].folder == "PERSONAL":
        score += 0.25
        
    reply = state.reply_sent_to.get("4")
    if reply and "approved" in reply.lower():
        score += 0.25
        
    return score

hard_task = TaskDefinition(
    name="Full Triage",
    difficulty="Hard",
    initial_emails=[
        Email(id="1", sender="vendor@supply.com", subject="Invoice #4992", body="Attached is the invoice.", timestamp="Monday"),
        Email(id="2", sender="deals@shoes.com", subject="50% OFF SALE", body="Buy now!", timestamp="Tuesday"),
        Email(id="3", sender="mom@home.com", subject="Dinner", body="Are you coming for dinner?", timestamp="Wednesday"),
        Email(id="4", sender="ceo@work.com", subject="Urgent: Proposal", body="Do you approve the new budget? Reply 'Approved'", timestamp="Thursday")
    ],
    grader=grade_hard_task,
    max_steps=20
)

TASKS = {
    "easy": easy_task,
    "medium": medium_task,
    "hard": hard_task
}
