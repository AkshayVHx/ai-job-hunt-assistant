"""Skill matching: exact overlap (Week 1) and semantic matching (Week 2)."""
import numpy as np


def match_skills(resume_skills: list[str], jd_skills: list[str]) -> dict:
    """Week 1 matcher: exact word overlap only."""
    resume = set(resume_skills)
    jd = set(jd_skills)
    matched = sorted(resume & jd)
    missing = sorted(jd - resume)
    score = round(100 * len(matched) / len(jd)) if jd else 0
    return {"score": score, "matched": matched, "missing": missing}


def _normalize(matrix: np.ndarray) -> np.ndarray:
    norms = np.linalg.norm(matrix, axis=1, keepdims=True)
    norms[norms == 0] = 1
    return matrix / norms


def match_skills_semantic(
    resume_skills: list[str],
    jd_skills: list[str],
    resume_vecs=None,
    jd_vecs=None,
    threshold: float = 0.80,
) -> dict:
    """Match each job skill to the most similar resume skill.

    A job skill counts as matched if it appears in the resume exactly, or if the
    cosine similarity of its embedding to the closest resume skill is >= threshold.
    If vectors are None, only exact matching is used.

    Returns {"score": int, "matched": [...], "missing": [...]}, where
      matched item: {"jd_skill", "resume_skill", "similarity"}
      missing item: {"jd_skill", "closest", "similarity"}  (closest may be None)
    """
    if not jd_skills:
        return {"score": 0, "matched": [], "missing": []}

    resume_set = set(resume_skills)
    sims = None
    if resume_vecs is not None and jd_vecs is not None and len(resume_skills) > 0:
        # Cosine similarity = dot product of unit-length vectors.
        sims = _normalize(np.asarray(jd_vecs, dtype=float)) @ _normalize(
            np.asarray(resume_vecs, dtype=float)
        ).T

    matched, missing = [], []
    for i, skill in enumerate(jd_skills):
        if skill in resume_set:
            matched.append({"jd_skill": skill, "resume_skill": skill, "similarity": 1.0})
            continue
        closest, best = None, 0.0
        if sims is not None:
            j = int(np.argmax(sims[i]))
            closest, best = resume_skills[j], float(sims[i][j])
        if closest is not None and best >= threshold:
            matched.append({"jd_skill": skill, "resume_skill": closest, "similarity": best})
        else:
            missing.append({"jd_skill": skill, "closest": closest, "similarity": best})

    score = round(100 * len(matched) / len(jd_skills))
    return {"score": score, "matched": matched, "missing": missing}
