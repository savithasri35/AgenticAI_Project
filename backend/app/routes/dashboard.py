import json
from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.models import User, Resume, SkillGapAnalysis, LearningRoadmap, RoadmapTask, CareerRole

dashboard_bp = Blueprint("dashboard", __name__)


def _current_user():
    uid = get_jwt_identity()
    return User.query.get(int(uid))


@dashboard_bp.get("/dashboard")
@jwt_required()
def dashboard():
    user = _current_user()
    if not user:
        return jsonify({"error": "User not found."}), 404

    profile = user.profile
    resume = Resume.query.filter_by(user_id=user.id).order_by(Resume.uploaded_at.desc()).first()
    analysis = SkillGapAnalysis.query.filter_by(user_id=user.id).order_by(SkillGapAnalysis.created_at.desc()).first()
    roadmap = LearningRoadmap.query.filter_by(user_id=user.id).order_by(LearningRoadmap.created_at.desc()).first()

    roadmap_progress = {"completed_tasks": 0, "total_tasks": 0, "percentage": 0}
    if roadmap:
        tasks = RoadmapTask.query.filter_by(roadmap_id=roadmap.id).all()
        total = len(tasks)
        completed = sum(1 for t in tasks if t.status == "completed")
        roadmap_progress = {
            "completed_tasks": completed,
            "total_tasks": total,
            "percentage": round((completed / total) * 100, 1) if total else 0,
        }

    history = SkillGapAnalysis.query.filter_by(user_id=user.id).order_by(SkillGapAnalysis.created_at.desc()).limit(5).all()

    resume_data = None
    if resume:
        skills = [{"name": ss.skill.name, "category": ss.skill.category} for ss in resume.student_skills]
        resume_data = {
            "id": resume.id,
            "filename": resume.filename,
            "uploaded_at": resume.uploaded_at.isoformat() if resume.uploaded_at else None,
            "skill_count": len(skills),
            "technical_count": sum(1 for s in skills if s["category"] == "technical"),
            "soft_count": sum(1 for s in skills if s["category"] == "soft"),
            "skills": skills,
        }

    analysis_data = None
    if analysis:
        missing = json.loads(analysis.missing_skills) if analysis.missing_skills else []
        matched = json.loads(analysis.matched_skills) if analysis.matched_skills else []
        analysis_data = {
            "id": analysis.id,
            "role_name": analysis.role.name if analysis.role else None,
            "match_percentage": analysis.match_percentage,
            "matched_count": len(matched),
            "missing_count": len(missing),
            "matched_skills": matched,
            "missing_skills": missing,
            "created_at": analysis.created_at.isoformat() if analysis.created_at else None,
        }

    target_role = None
    if profile and profile.target_role_id:
        role = CareerRole.query.get(profile.target_role_id)
        if role:
            target_role = {"id": role.id, "name": role.name}

    return jsonify({
        "profile": {
            "full_name": profile.full_name if profile else "",
            "email": user.email,
            "college_name": profile.college_name if profile else "",
            "department": profile.department if profile else "",
            "graduation_year": profile.graduation_year if profile else None,
            "career_interests": profile.career_interests if profile else "",
            "target_role": target_role,
        },
        "resume": resume_data,
        "analysis": analysis_data,
        "roadmap_progress": roadmap_progress,
        "history": [
            {
                "id": h.id,
                "role_name": h.role.name if h.role else None,
                "match_percentage": h.match_percentage,
                "created_at": h.created_at.isoformat() if h.created_at else None,
            } for h in history
        ]
    })
