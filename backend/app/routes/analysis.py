import json
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.models import db, User, Resume, CareerRole, SkillGapAnalysis, StudentProfile
from app.services.analysis_service import compute_gap, generate_roadmap, recommend_careers

analysis_bp = Blueprint("analysis", __name__)


def _current_user():
    uid = get_jwt_identity()
    return User.query.get(int(uid))


@analysis_bp.post("/skill-gap/analyze")
@jwt_required()
def analyze_skill_gap():
    user = _current_user()
    if not user:
        return jsonify({"error": "User not found."}), 404
    data = request.get_json() or {}
    role_id = data.get("role_id")
    if not role_id:
        return jsonify({"error": "role_id is required."}), 400

    role = CareerRole.query.get(int(role_id))
    if not role:
        return jsonify({"error": "Selected career role was not found."}), 404

    resume = Resume.query.filter_by(user_id=user.id).order_by(Resume.uploaded_at.desc()).first()
    if not resume:
        return jsonify({"error": "Please upload a resume before running skill gap analysis."}), 400

    student_skill_names = [ss.skill.name for ss in resume.student_skills]
    gap = compute_gap(student_skill_names, role)

    analysis = SkillGapAnalysis(
        user_id=user.id,
        resume_id=resume.id,
        role_id=role.id,
        match_percentage=gap["match_percentage"],
        matched_skills=json.dumps(gap["matched_skills"]),
        missing_skills=json.dumps(gap["missing_skills"]),
    )
    db.session.add(analysis)
    db.session.flush()

    # Update profile target role
    profile = user.profile
    if not profile:
        profile = StudentProfile(user_id=user.id, full_name=user.email.split('@')[0])
        db.session.add(profile)
    profile.target_role_id = role.id

    roadmap = generate_roadmap(analysis, gap["missing_skills"])

    # Career suggestions based on resume skills
    suggestions = recommend_careers(student_skill_names, limit=5)

    db.session.commit()

    return jsonify({
        "message": "Skill gap analysis completed.",
        "analysis": {
            "id": analysis.id,
            "role": {"id": role.id, "name": role.name},
            "match_percentage": gap["match_percentage"],
            "matched_skills": gap["matched_skills"],
            "missing_skills": gap["missing_skills"],
            "matched_count": gap["matched_count"],
            "missing_count": gap["missing_count"],
            "total_required": gap["total_required"],
            "note": "This percentage reflects selected role skill requirements only and is not a hiring prediction.",
            "created_at": analysis.created_at.isoformat() if analysis.created_at else None,
        },
        "roadmap": {
            "id": roadmap.id,
            "title": roadmap.title,
            "task_count": len(roadmap.tasks),
        },
        "career_suggestions": suggestions,
    })


@analysis_bp.get("/analysis/latest")
@jwt_required()
def latest_analysis():
    user = _current_user()
    if not user:
        return jsonify({"error": "User not found."}), 404
    analysis = SkillGapAnalysis.query.filter_by(user_id=user.id).order_by(SkillGapAnalysis.created_at.desc()).first()
    if not analysis:
        return jsonify({"analysis": None})
    return jsonify({
        "analysis": {
            "id": analysis.id,
            "role": {"id": analysis.role.id, "name": analysis.role.name},
            "match_percentage": analysis.match_percentage,
            "matched_skills": json.loads(analysis.matched_skills) if analysis.matched_skills else [],
            "missing_skills": json.loads(analysis.missing_skills) if analysis.missing_skills else [],
            "created_at": analysis.created_at.isoformat() if analysis.created_at else None,
            "resume_id": analysis.resume_id,
        }
    })


@analysis_bp.get("/analysis/history")
@jwt_required()
def analysis_history():
    user = _current_user()
    if not user:
        return jsonify({"error": "User not found."}), 404
    items = SkillGapAnalysis.query.filter_by(user_id=user.id).order_by(SkillGapAnalysis.created_at.desc()).limit(10).all()
    return jsonify({
        "history": [
            {
                "id": a.id,
                "role_name": a.role.name if a.role else None,
                "match_percentage": a.match_percentage,
                "created_at": a.created_at.isoformat() if a.created_at else None,
            } for a in items
        ]
    })


@analysis_bp.get("/recommendations/careers")
@jwt_required()
def career_recommendations():
    user = _current_user()
    if not user:
        return jsonify({"error": "User not found."}), 404
    resume = Resume.query.filter_by(user_id=user.id).order_by(Resume.uploaded_at.desc()).first()
    if not resume:
        return jsonify({"error": "Upload a resume first to get career recommendations."}), 400
    student_skill_names = [ss.skill.name for ss in resume.student_skills]
    return jsonify({"recommendations": recommend_careers(student_skill_names, limit=6)})
