from __future__ import annotations
from typing import Dict, Any, List

def summarize_candidate(extracted: Dict[str, Any], top_points: int = 3) -> Dict[str, Any]:
    name = extracted.get("name") or "Candidate"
    skills = extracted.get("skills", [])
    exp = extracted.get("experience_years")

    quals: List[str] = []
    if exp:
        quals.append(f"~{exp} years experience")
    if skills:
        quals.append("Key skills: " + ", ".join(skills[:8]))

    rec_topics = []
    if skills:
        rec_topics.append("Discuss recent projects using top skills")
    rec_topics.append("System design & problem solving")

    concerns = []
    if not exp:
        concerns.append("Experience years not clearly stated")
    if len(skills) < 3:
        concerns.append("Limited explicit skills listed")

    return {
        "executive_summary": f"{name} appears to be a fit based on textual similarity and skills extraction.",
        "key_qualifications": quals[:top_points],
        "recommended_interview_topics": rec_topics[:top_points],
        "potential_concerns": concerns[:top_points],
        "overall_recommendation": "strong_candidate" if len(skills) >= 5 else "consider",
        "confidence_score": 0.75 if len(skills) >= 5 else 0.6,
    }
