import json
from datetime import datetime
from app.models import db, CareerRole, RoleSkill, Skill, Course, LearningRoadmap, RoadmapTask, SkillGapAnalysis


SKILL_OBJECTIVES = {
    "Python": ["Understand Python syntax and data types", "Write functions and scripts", "Work with files and modules"],
    "JavaScript": ["Learn JS syntax and DOM basics", "Understand async JS (promises)", "Build interactive browser features"],
    "HTML": ["Learn semantic HTML structure", "Build accessible forms and pages", "Use best-practice document layout"],
    "CSS": ["Style layouts with Flexbox/Grid", "Build responsive pages", "Understand reusable styling patterns"],
    "React": ["Understand components and props", "Manage state with hooks", "Build multi-page UI with routing"],
    "Flask": ["Create Flask routes and APIs", "Handle requests and validation", "Connect Flask with a database"],
    "SQL": ["Write SELECT/INSERT/UPDATE queries", "Understand joins and relationships", "Design simple normalized schemas"],
    "Git": ["Learn commits and branching", "Use GitHub for remote repos", "Practice collaboration workflows"],
    "REST APIs": ["Understand HTTP methods and status codes", "Design and consume REST endpoints", "Handle JSON and errors"],
    "Node.js": ["Understand Node runtime basics", "Build APIs with Express", "Work with npm packages"],
    "Docker": ["Understand containers and images", "Write a Dockerfile", "Run apps with Docker"],
    "Machine Learning": ["Understand ML workflow", "Train and evaluate basic models", "Avoid overfitting and leakage"],
    "Data Analysis": ["Clean and explore datasets", "Compute summary insights", "Communicate findings clearly"],
    "Pandas": ["Manipulate DataFrames", "Clean missing/dirty data", "Group and aggregate data"],
    "NumPy": ["Work with arrays", "Perform vectorized operations", "Use numerical routines"],
    "Data Visualization": ["Choose appropriate charts", "Build clear visualizations", "Tell a data story"],
    "Statistics": ["Understand distributions and averages", "Interpret correlation and variance", "Apply basic statistical thinking"],
    "AWS": ["Understand core AWS services", "Deploy a simple app", "Learn basic IAM and security"],
    "Linux": ["Use shell commands confidently", "Manage files and permissions", "Understand processes and services"],
    "Cybersecurity": ["Understand common threats", "Learn security fundamentals", "Practice safe security habits"],
    "Networking": ["Understand TCP/IP and DNS", "Learn ports and protocols", "Debug basic network issues"],
    "CI/CD": ["Understand pipeline stages", "Automate tests/builds", "Deploy with confidence"],
}

DEPENDENCY_ORDER = {
    "HTML": 1, "CSS": 2, "JavaScript": 3, "TypeScript": 4, "React": 5,
    "Python": 1, "SQL": 2, "Flask": 3, "Django": 3, "REST APIs": 4,
    "Git": 1, "Linux": 1, "Networking": 2, "Docker": 3, "CI/CD": 4, "Kubernetes": 5, "Terraform": 4,
    "Excel": 1, "Statistics": 2, "Data Analysis": 2, "Pandas": 3, "NumPy": 3, "Data Visualization": 4,
    "Machine Learning": 5, "Scikit-learn": 5, "Deep Learning": 6, "TensorFlow": 6, "PyTorch": 6,
    "NLP": 6, "Computer Vision": 6, "AWS": 3, "Azure": 3, "GCP": 3,
    "Cybersecurity": 2, "SIEM": 3, "Penetration Testing": 4,
    "Mobile Development": 1, "React Native": 3, "Flutter": 3, "Firebase": 4,
}


def _json_load(value, default):
    if not value:
        return default
    try:
        return json.loads(value)
    except Exception:
        return default


def _resources_for_skill(skill_name):
    courses = Course.query.filter_by(skill_name=skill_name).limit(2).all()
    if courses:
        return [{"title": c.title, "platform": c.platform, "url": c.url} for c in courses]
    return [{"title": f"{skill_name} learning resources", "platform": "YouTube", "url": "https://www.youtube.com/results?search_query=" + skill_name.replace(' ', '+')}]


def compute_gap(student_skill_names, role: CareerRole):
    """
    Compare student skills against a role.
    Match percentage is based on REQUIRED skill weights only:
    (Matched Required Skill Weight / Total Required Skill Weight) * 100
    Preferred skills are returned separately for display/recommendations.
    """
    student_set = {s.strip().lower() for s in student_skill_names if s and s.strip()}
    role_skills = RoleSkill.query.filter_by(role_id=role.id).join(Skill).all()

    matched_required = []
    missing_required = []
    matched_preferred = []
    missing_preferred = []
    total_required_weight = 0.0
    matched_required_weight = 0.0

    for rs in role_skills:
        skill_name = rs.skill.name
        weight = float(rs.importance_weight or 1.0)
        is_required = bool(rs.is_required)
        item = {
            "name": skill_name,
            "category": rs.skill.category,
            "importance_weight": weight,
            "required": is_required,
        }
        has_skill = skill_name.lower() in student_set
        if is_required:
            total_required_weight += weight
            if has_skill:
                matched_required_weight += weight
                matched_required.append(item)
            else:
                missing_required.append(item)
        else:
            (matched_preferred if has_skill else missing_preferred).append(item)

    match_percentage = round((matched_required_weight / total_required_weight) * 100, 2) if total_required_weight > 0 else 0.0

    # sort: weight desc then name
    def _sort(items):
        return sorted(items, key=lambda x: (-x["importance_weight"], x["name"].lower()))

    matched_required = _sort(matched_required)
    missing_required = _sort(missing_required)
    matched_preferred = _sort(matched_preferred)
    missing_preferred = _sort(missing_preferred)

    matched = matched_required + matched_preferred
    missing = missing_required + missing_preferred

    return {
        "role": {"id": role.id, "name": role.name, "description": role.description},
        "match_percentage": match_percentage,
        "total_weight": round(total_required_weight, 2),
        "matched_weight": round(matched_required_weight, 2),
        "matched_skills": matched,
        "missing_skills": missing,
        "matched_required_skills": matched_required,
        "missing_required_skills": missing_required,
        "matched_preferred_skills": matched_preferred,
        "missing_preferred_skills": missing_preferred,
        "matched_count": len(matched),
        "missing_count": len(missing),
        "total_required": len(matched_required) + len(missing_required),
    }


def generate_roadmap(analysis: SkillGapAnalysis, missing_skills):
    # remove existing roadmap for this analysis if any
    existing = LearningRoadmap.query.filter_by(analysis_id=analysis.id).first()
    if existing:
        db.session.delete(existing)
        db.session.flush()

    roadmap = LearningRoadmap(
        analysis_id=analysis.id,
        user_id=analysis.user_id,
        role_id=analysis.role_id,
        title=f"Roadmap for {analysis.role.name}",
    )
    db.session.add(roadmap)
    db.session.flush()

    # Order missing skills by dependency then importance
    ordered = sorted(
        missing_skills,
        key=lambda x: (DEPENDENCY_ORDER.get(x["name"], 50), -float(x.get("importance_weight", 1)), x["name"].lower())
    )

    week_cursor = 1
    for item in ordered:
        name = item["name"]
        weight = float(item.get("importance_weight", 1))
        duration_weeks = 2 if weight >= 1.2 else 1
        est_hours = 10 if duration_weeks == 2 else 6
        objectives = SKILL_OBJECTIVES.get(name, [
            f"Learn {name} fundamentals",
            f"Practice {name} with hands-on exercises",
            f"Apply {name} in a mini project"
        ])
        resources = _resources_for_skill(name)
        exercises = [
            f"Complete a beginner tutorial on {name}",
            f"Build a small exercise using {name}",
            f"Document what you learned about {name}"
        ]
        task = RoadmapTask(
            roadmap_id=roadmap.id,
            skill_name=name,
            week_start=week_cursor,
            week_end=week_cursor + duration_weeks - 1,
            objectives=json.dumps(objectives),
            resources=json.dumps(resources),
            exercises=json.dumps(exercises),
            mini_project=f"Mini project: apply {name} in a small practical task",
            estimated_hours=est_hours,
            status="pending",
        )
        db.session.add(task)
        week_cursor += duration_weeks

    # Capstone project task
    capstone_week = week_cursor
    db.session.add(RoadmapTask(
        roadmap_id=roadmap.id,
        skill_name="Capstone Project",
        week_start=capstone_week,
        week_end=capstone_week + 1,
        objectives=json.dumps(["Combine learned skills into one project", "Build and test an end-to-end solution", "Publish project and README"]),
        resources=json.dumps([{"title": "How to Build a Portfolio Project", "platform": "YouTube", "url": "https://www.youtube.com/results?search_query=software+portfolio+project+guide"}]),
        exercises=json.dumps(["Plan features", "Implement MVP", "Write documentation"]),
        mini_project=f"Build a capstone project aligned to {analysis.role.name}",
        estimated_hours=12,
        status="pending",
    ))

    db.session.commit()
    return roadmap


def recommend_careers(student_skill_names, limit=5):
    student_set = {s.strip().lower() for s in student_skill_names if s and s.strip()}
    roles = CareerRole.query.all()
    results = []
    for role in roles:
        gap = compute_gap(list(student_set), role)
        matched_names = [s["name"] for s in gap["matched_skills"]]
        missing_names = [s["name"] for s in gap["missing_skills"][:5]]
        # simple explainable reason
        if matched_names:
            reason = f"Matches your skills in {', '.join(matched_names[:4])}." + (" Some key skills are still missing." if missing_names else " Strong overlap with role requirements.")
        else:
            reason = "Limited overlap detected so far; this role may require foundational upskilling."
        results.append({
            "role_id": role.id,
            "role_name": role.name,
            "description": role.description,
            "match_percentage": gap["match_percentage"],
            "matched_skills": matched_names,
            "missing_skills": missing_names,
            "reason": reason,
        })
    results.sort(key=lambda x: (-x["match_percentage"], x["role_name"]))
    return results[:limit]
