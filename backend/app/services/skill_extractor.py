import re
from typing import List, Dict

# Skill dictionary with aliases. Names should match seeded Skill.name values.
SKILL_CATALOG = [
    # Technical
    {"name": "Python", "category": "technical", "aliases": ["python", "python3"]},
    {"name": "Java", "category": "technical", "aliases": ["java"]},
    {"name": "C++", "category": "technical", "aliases": ["c++", "cpp"]},
    {"name": "JavaScript", "category": "technical", "aliases": ["javascript", "js", "ecmascript"]},
    {"name": "TypeScript", "category": "technical", "aliases": ["typescript", "ts"]},
    {"name": "HTML", "category": "technical", "aliases": ["html", "html5"]},
    {"name": "CSS", "category": "technical", "aliases": ["css", "css3"]},
    {"name": "React", "category": "technical", "aliases": ["react", "react.js", "reactjs"]},
    {"name": "Node.js", "category": "technical", "aliases": ["node.js", "nodejs", "node"]},
    {"name": "Express.js", "category": "technical", "aliases": ["express", "express.js", "expressjs"]},
    {"name": "Flask", "category": "technical", "aliases": ["flask"]},
    {"name": "Django", "category": "technical", "aliases": ["django"]},
    {"name": "SQL", "category": "technical", "aliases": ["sql", "mysql", "postgresql", "postgres", "sqlite"]},
    {"name": "MongoDB", "category": "technical", "aliases": ["mongodb", "mongo"]},
    {"name": "REST APIs", "category": "technical", "aliases": ["rest api", "rest apis", "restful", "restful api", "restful apis"]},
    {"name": "Git", "category": "technical", "aliases": ["git", "github", "version control"]},
    {"name": "Docker", "category": "technical", "aliases": ["docker"]},
    {"name": "Kubernetes", "category": "technical", "aliases": ["kubernetes", "k8s"]},
    {"name": "AWS", "category": "technical", "aliases": ["aws", "amazon web services"]},
    {"name": "Azure", "category": "technical", "aliases": ["azure", "microsoft azure"]},
    {"name": "GCP", "category": "technical", "aliases": ["gcp", "google cloud", "google cloud platform"]},
    {"name": "Linux", "category": "technical", "aliases": ["linux", "unix"]},
    {"name": "Machine Learning", "category": "technical", "aliases": ["machine learning", "ml"]},
    {"name": "Deep Learning", "category": "technical", "aliases": ["deep learning", "dl"]},
    {"name": "Data Analysis", "category": "technical", "aliases": ["data analysis", "data analytics"]},
    {"name": "Data Visualization", "category": "technical", "aliases": ["data visualization", "data visualisation"]},
    {"name": "Pandas", "category": "technical", "aliases": ["pandas"]},
    {"name": "NumPy", "category": "technical", "aliases": ["numpy"]},
    {"name": "Scikit-learn", "category": "technical", "aliases": ["scikit-learn", "sklearn", "scikit learn"]},
    {"name": "TensorFlow", "category": "technical", "aliases": ["tensorflow"]},
    {"name": "PyTorch", "category": "technical", "aliases": ["pytorch"]},
    {"name": "NLP", "category": "technical", "aliases": ["nlp", "natural language processing"]},
    {"name": "Computer Vision", "category": "technical", "aliases": ["computer vision", "cv"]},
    {"name": "Statistics", "category": "technical", "aliases": ["statistics", "statistical analysis"]},
    {"name": "Excel", "category": "technical", "aliases": ["excel", "microsoft excel"]},
    {"name": "Power BI", "category": "technical", "aliases": ["power bi", "powerbi"]},
    {"name": "Tableau", "category": "technical", "aliases": ["tableau"]},
    {"name": "Cybersecurity", "category": "technical", "aliases": ["cybersecurity", "cyber security", "information security"]},
    {"name": "Networking", "category": "technical", "aliases": ["networking", "computer networks", "tcp/ip"]},
    {"name": "Penetration Testing", "category": "technical", "aliases": ["penetration testing", "pen testing", "pentesting"]},
    {"name": "SIEM", "category": "technical", "aliases": ["siem", "splunk"]},
    {"name": "CI/CD", "category": "technical", "aliases": ["ci/cd", "ci cd", "continuous integration", "continuous deployment"]},
    {"name": "Terraform", "category": "technical", "aliases": ["terraform"]},
    {"name": "Mobile Development", "category": "technical", "aliases": ["mobile development", "android development", "ios development"]},
    {"name": "React Native", "category": "technical", "aliases": ["react native", "react-native"]},
    {"name": "Flutter", "category": "technical", "aliases": ["flutter"]},
    {"name": "Kotlin", "category": "technical", "aliases": ["kotlin"]},
    {"name": "Swift", "category": "technical", "aliases": ["swift"]},
    {"name": "Firebase", "category": "technical", "aliases": ["firebase"]},
    {"name": "Testing", "category": "technical", "aliases": ["testing", "unit testing", "software testing", "pytest", "jest"]},
    # Soft skills
    {"name": "Communication", "category": "soft", "aliases": ["communication", "communication skills"]},
    {"name": "Problem Solving", "category": "soft", "aliases": ["problem solving", "problem-solving"]},
    {"name": "Teamwork", "category": "soft", "aliases": ["teamwork", "team work", "collaboration"]},
    {"name": "Leadership", "category": "soft", "aliases": ["leadership"]},
    {"name": "Time Management", "category": "soft", "aliases": ["time management"]},
    {"name": "Adaptability", "category": "soft", "aliases": ["adaptability"]},
]

# Precompile alias patterns for safe phrase-boundary matching.
_COMPILED = []
for item in SKILL_CATALOG:
    patterns = []
    for alias in item["aliases"]:
        a = alias.strip().lower()
        if not a:
            continue
        # Escape then allow flexible whitespace
        escaped = re.escape(a).replace(r"\ ", r"\s+")
        # Use boundaries that work for symbols like c++ / node.js
        pattern = re.compile(r"(?<![A-Za-z0-9])" + escaped + r"(?![A-Za-z0-9])", re.IGNORECASE)
        patterns.append(pattern)
    _COMPILED.append({"name": item["name"], "category": item["category"], "aliases": item["aliases"], "patterns": patterns})


def normalize_text(text: str) -> str:
    text = text or ""
    text = text.replace("\u00a0", " ")
    return text


def extract_skills(text: str) -> List[Dict]:
    """Return list of detected skills with name/category/confidence/source."""
    normalized = normalize_text(text)
    if not normalized.strip():
        return []
    found = []
    for item in _COMPILED:
        matches = 0
        for pat in item["patterns"]:
            m = pat.findall(normalized)
            if m:
                matches += len(m)
        if matches > 0:
            # Confidence is heuristic and capped; presence-based (no invented skills)
            confidence = min(1.0, 0.7 + 0.1 * min(matches, 3))
            found.append({
                "name": item["name"],
                "category": item["category"],
                "confidence": round(confidence, 2),
                "evidence_count": matches,
            })
    # sort technical first then soft, by name
    found.sort(key=lambda x: (0 if x["category"] == "technical" else 1, x["name"].lower()))
    return found


def get_catalog_names():
    return [s["name"] for s in SKILL_CATALOG]
