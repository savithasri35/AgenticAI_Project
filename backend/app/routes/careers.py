import json
from flask import Blueprint, jsonify
from flask_jwt_extended import jwt_required
from app.models import CareerRole, RoleSkill

careers_bp = Blueprint("careers", __name__)


@careers_bp.get("/careers")
@jwt_required()
def list_careers():
    roles = CareerRole.query.order_by(CareerRole.name.asc()).all()
    result = []
    for role in roles:
        skills = []
        for rs in RoleSkill.query.filter_by(role_id=role.id).all():
            skills.append({
                "name": rs.skill.name,
                "category": rs.skill.category,
                "importance_weight": rs.importance_weight,
                "required": rs.is_required,
            })
        skills.sort(key=lambda x: (not x["required"], -x["importance_weight"], x["name"].lower()))
        result.append({
            "id": role.id,
            "name": role.name,
            "description": role.description,
            "recommended_projects": json.loads(role.recommended_projects) if role.recommended_projects else [],
            "skills": skills,
            "required_skills": [s for s in skills if s["required"]],
            "preferred_skills": [s for s in skills if not s["required"]],
        })
    return jsonify({"careers": result})
