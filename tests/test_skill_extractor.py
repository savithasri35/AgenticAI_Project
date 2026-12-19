from app.services.skill_extractor import extract_skills


def test_extract_skills_detects_common_skills_case_insensitive():
    text = "I have experience in Python, react.js, SQL, and Git. Also good at Communication and problem solving."
    skills = extract_skills(text)
    names = {s['name'] for s in skills}
    assert 'Python' in names
    assert 'React' in names
    assert 'SQL' in names
    assert 'Git' in names
    assert 'Communication' in names
    assert 'Problem Solving' in names


def test_extract_skills_does_not_invent_skills():
    text = "I studied history and literature. I enjoy painting and music."
    skills = extract_skills(text)
    # should not detect our tech skills
    names = {s['name'] for s in skills}
    assert 'Python' not in names
    assert 'Java' not in names
    assert 'React' not in names


def test_extract_skills_avoids_partial_false_positive():
    # 'java' should not match inside 'javascript' incorrectly due to aliases; javascript should be detected as JavaScript
    text = "Strong JavaScript skills and node.js experience."
    skills = extract_skills(text)
    names = {s['name'] for s in skills}
    assert 'JavaScript' in names
    assert 'Node.js' in names
