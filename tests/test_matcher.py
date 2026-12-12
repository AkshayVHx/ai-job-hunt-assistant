from src.matcher import match_skills


def test_basic_overlap():
    r = match_skills(["python", "sql", "xgboost"], ["python", "sql", "docker", "aws"])
    assert r["score"] == 50
    assert r["matched"] == ["python", "sql"]
    assert r["missing"] == ["aws", "docker"]


def test_empty_jd():
    assert match_skills(["python"], [])["score"] == 0
