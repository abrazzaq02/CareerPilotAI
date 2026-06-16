"""Application tracking is implemented in backend.main routes.
This file is kept so the project structure clearly shows the Application Agent boundary.
Future production upgrade: move tracker logic here and add reminders/follow-up scheduling.
"""

VALID_STATUSES = [
    "Saved",
    "Applied",
    "Interview Scheduled",
    "Assessment Pending",
    "Rejected",
    "Offer Received",
]


def next_action_for_status(status: str) -> str:
    return {
        "Saved": "Review ATS match, generate cover letter, then apply.",
        "Applied": "Schedule a follow-up after 5–7 business days.",
        "Interview Scheduled": "Practice role-specific interview questions.",
        "Assessment Pending": "Prepare coding/technical assessment materials.",
        "Rejected": "Record feedback and improve resume keywords.",
        "Offer Received": "Compare compensation, role quality, and growth potential.",
    }.get(status, "Update status and notes.")
