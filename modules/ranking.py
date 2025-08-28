from __future__ import annotations
from typing import Dict, Any, List, Tuple
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

def compute_similarity(resume_text: str, job_text: str) -> float:
    corpus = [job_text, resume_text]
    tfidf = TfidfVectorizer(stop_words="english")
    X = tfidf.fit_transform(corpus)
    sim = cosine_similarity(X[0:1], X[1:2])[0, 0]
    return float(sim)

def skill_match_score(resume_skills: List[str], jd_keywords: List[str]) -> float:
    if not jd_keywords:
        return 0.0
    rset = set(s.lower() for s in resume_skills)
    jset = set(k.lower() for k in jd_keywords)
    inter = rset & jset
    return len(inter) / max(1, len(jset))

def rank_candidate(
    resume_text: str,
    extracted: Dict[str, Any],
    job_text: str,
    jd_keywords: List[str],
    weights: Tuple[float, float] = (0.7, 0.3),
) -> Dict[str, Any]:
    sim = compute_similarity(resume_text, job_text)
    sm = skill_match_score(extracted.get("skills", []), jd_keywords)
    overall = float(weights[0] * sim + weights[1] * sm)

    gaps = sorted(set(k.lower() for k in jd_keywords) - set(s.lower() for s in extracted.get("skills", [])))

    return {
        "overall_score": round(overall, 4),
        "scoring_breakdown": {
            "semantic_similarity": round(sim, 4),
            "skill_match": round(sm, 4),
        },
        "skill_gaps": gaps[:10],
    }
