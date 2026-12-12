"""Week 1 matcher: simple skill overlap. Week 2 replaces this with embeddings."""


def match_skills(resume_skills: list[str], jd_skills: list[str]) -> dict:
    resume = set(resume_skills)
    jd = set(jd_skills)
    matched = sorted(resume & jd)
    missing = sorted(jd - resume)
    score = round(100 * len(matched) / len(jd)) if jd else 0
    return {"score": score, "matched": matched, "missing": missing}
