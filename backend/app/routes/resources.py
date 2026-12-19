import json
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.models import User, Course, Project, CareerRole, SkillGapAnalysis, StudentProfile

resources_bp = Blueprint("resources", __name__)


def _current_user():
    uid = get_jwt_identity()
    return User.query.get(int(uid))


@resources_bp.get("/courses")
@jwt_required()
def get_courses():
    user = _current_user()
    if not user:
        return jsonify({"error": "User not found."}), 404

    skill = (request.args.get("skill") or "").strip()
    if skill:
        courses = Course.query.filter(Course.skill_name.ilike(skill)).all()
    else:
        # default: courses for missing skills from latest analysis
        analysis = SkillGapAnalysis.query.filter_by(user_id=user.id).order_by(SkillGapAnalysis.created_at.desc()).first()
        if analysis and analysis.missing_skills:
            missing = json.loads(analysis.missing_skills)
            names = [m.get("name") for m in missing if m.get("name")]
            courses = []
            seen = set()
            for name in names:
                for c in Course.query.filter_by(skill_name=name).all():
                    key = (c.skill_name.lower(), c.url)
                    if key not in seen:
                        seen.add(key)
                        courses.append(c)
        else:
            courses = Course.query.order_by(Course.skill_name.asc()).limit(20).all()

    return jsonify({
        "courses": [
            {
                "id": c.id,
                "skill_name": c.skill_name,
                "title": c.title,
                "platform": c.platform,
                "url": c.url,
                "difficulty": c.difficulty,
                "duration": c.duration,
            } for c in courses
        ]
    })


@resources_bp.get("/projects")
@jwt_required()
def get_projects():
    user = _current_user()
    if not user:
        return jsonify({"error": "User not found."}), 404

    role_name = (request.args.get("role") or "").strip()
    role = None
    if role_name:
        role = CareerRole.query.filter(CareerRole.name.ilike(role_name)).first()
    if not role:
        # prefer latest analysis role, then profile target role
        analysis = SkillGapAnalysis.query.filter_by(user_id=user.id).order_by(SkillGapAnalysis.created_at.desc()).first()
        if analysis and analysis.role:
            role = analysis.role
        elif user.profile and user.profile.target_role_id:
            role = CareerRole.query.get(user.profile.target_role_id)

    if not role:
        # return a small default set
        projects = Project.query.limit(10).all()
        return jsonify({"role": None, "projects": [_project_to_dict(p) for p in projects]})

    projects = Project.query.filter_by(role_name=role.name).all()
    return jsonify({
        "role": {"id": role.id, "name": role.name},
        "projects": [_project_to_dict(p) for p in projects]
    })


def _project_to_dict(p: Project):
    return {
        "id": p.id,
        "role_name": p.role_name,
        "title": p.title,
        "description": p.description,
        "difficulty": p.difficulty,
        "required_skills": json.loads(p.required_skills) if p.required_skills else [],
        "learning_outcomes": json.loads(p.learning_outcomes) if p.learning_outcomes else [],
    }
