from src.matcher import match_skills, match_skills_semantic


def test_basic_overlap():
    r = match_skills(["python", "sql", "xgboost"], ["python", "sql", "docker", "aws"])
    assert r["score"] == 50
    assert r["matched"] == ["python", "sql"]
    assert r["missing"] == ["aws", "docker"]


def test_empty_jd():
    assert match_skills(["python"], [])["score"] == 0


# Fake 3D vectors: "pytorch" points almost the same way as "tensorflow".
RESUME = ["python", "tensorflow"]
RESUME_VECS = [[1, 0, 0], [0, 1, 0]]
JD = ["docker", "pytorch", "python"]
JD_VECS = [[0, 0, 1], [0, 0.95, 0.31], [1, 0, 0]]


def test_semantic_matches_similar_skill():
    r = match_skills_semantic(RESUME, JD, RESUME_VECS, JD_VECS, threshold=0.9)
    matched = {m["jd_skill"]: m["resume_skill"] for m in r["matched"]}
    assert matched == {"pytorch": "tensorflow", "python": "python"}
    assert [m["jd_skill"] for m in r["missing"]] == ["docker"]
    assert r["score"] == 67


def test_semantic_threshold_is_respected():
    r = match_skills_semantic(RESUME, JD, RESUME_VECS, JD_VECS, threshold=0.99)
    assert r["score"] == 33
    missing = {m["jd_skill"]: m["closest"] for m in r["missing"]}
    assert missing["pytorch"] == "tensorflow"


def test_without_vectors_falls_back_to_exact():
    r = match_skills_semantic(RESUME, JD)
    assert r["score"] == 33
    assert all(m["closest"] is None for m in r["missing"])


def test_semantic_empty_jd():
    assert match_skills_semantic(RESUME, [], RESUME_VECS, [])["score"] == 0
