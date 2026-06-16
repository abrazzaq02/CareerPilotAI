"""Career Orchestrator placeholder.

In a production LangGraph version, this module becomes the graph controller:
Resume Agent -> GitHub Agent -> Job Discovery Agent -> ATS Agent -> Cover Letter Agent -> Tracker Agent.
The current MVP keeps routes simple for readability and portfolio demonstration.
"""

from dataclasses import dataclass


@dataclass
class CareerWorkflowState:
    user_id: int
    resume_ready: bool = False
    github_ready: bool = False
    jobs_ready: bool = False
    ats_ready: bool = False


def next_best_step(state: CareerWorkflowState) -> str:
    if not state.resume_ready:
        return "Upload and analyze your resume."
    if not state.github_ready:
        return "Analyze your GitHub portfolio."
    if not state.jobs_ready:
        return "Search internships that match your target role."
    if not state.ats_ready:
        return "Run ATS matching for your best job card."
    return "Generate cover letters and start applying."
