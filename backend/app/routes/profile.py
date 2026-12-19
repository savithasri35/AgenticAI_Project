from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.models import db, User, StudentProfile, CareerRole

profile_bp = Blueprint("profile", __name__)


def _current_user():
    uid = get_jwt_identity()
    return User.query.get(int(uid))


@profile_bp.get("/profile")
@jwt_required()
def get_profile():
    user = _current_user()
    if not user:
        return jsonify({"error": "User not found."}), 404
    p = user.profile
    target_role = None
    if p and p.target_role_id:
        role = CareerRole.query.get(p.target_role_id)
        if role:
            target_role = {"id": role.id, "name": role.name}
    return jsonify({
        "id": user.id,
        "email": user.email,
        "full_name": p.full_name if p else "",
        "college_name": p.college_name if p else "",
        "department": p.department if p else "",
        "graduation_year": p.graduation_year if p else None,
        "career_interests": p.career_interests if p else "",
        "target_role": target_role,
        "created_at": user.created_at.isoformat() if user.created_at else None,
    })


@profile_bp.put("/profile")
@jwt_required()
def update_profile():
    user = _current_user()
    if not user:
        return jsonify({"error": "User not found."}), 404
    data = request.get_json() or {}
    p = user.profile
    if not p:
        p = StudentProfile(user_id=user.id, full_name=data.get("full_name") or "Student")
        db.session.add(p)

    if "full_name" in data:
        name = (data.get("full_name") or "").strip()
        if not name:
            return jsonify({"error": "Full name cannot be empty."}), 400
        p.full_name = name
    if "college_name" in data:
        p.college_name = (data.get("college_name") or "").strip() or None
    if "department" in data:
        p.department = (data.get("department") or "").strip() or None
    if "career_interests" in data:
        p.career_interests = (data.get("career_interests") or "").strip() or None
    if "graduation_year" in data:
        gy = data.get("graduation_year")
        if gy in (None, ""):
            p.graduation_year = None
        else:
            try:
                gy = int(gy)
            except ValueError:
                return jsonify({"error": "Graduation year must be a number."}), 400
            if gy < 1990 or gy > 2045:
                return jsonify({"error": "Graduation year must be between 1990 and 2045."}), 400
            p.graduation_year = gy
    if "target_role_id" in data:
        role_id = data.get("target_role_id")
        if role_id in (None, ""):
            p.target_role_id = None
        else:
            role = CareerRole.query.get(int(role_id))
            if not role:
                return jsonify({"error": "Invalid target role."}), 400
            p.target_role_id = role.id

    db.session.commit()
    return jsonify({"message": "Profile updated successfully."})
