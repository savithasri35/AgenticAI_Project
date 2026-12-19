import os
import json
from datetime import datetime
from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity
from werkzeug.utils import secure_filename
from app.models import db, User, Resume, StudentSkill, Skill
from app.services.resume_parser import parse_resume, allowed_file
from app.services.skill_extractor import extract_skills

resume_bp = Blueprint("resume", __name__)


def _current_user():
    uid = get_jwt_identity()
    return User.query.get(int(uid))


def _resume_to_dict(resume: Resume, include_text=False):
    skills = []
    for ss in resume.student_skills:
        skills.append({
            "name": ss.skill.name,
            "category": ss.skill.category,
            "confidence": ss.confidence,
        })
    skills.sort(key=lambda x: (0 if x["category"] == "technical" else 1, x["name"].lower()))
    data = {
        "id": resume.id,
        "filename": resume.filename,
        "uploaded_at": resume.uploaded_at.isoformat() if resume.uploaded_at else None,
        "education": json.loads(resume.education) if resume.education else [],
        "projects": json.loads(resume.projects) if resume.projects else [],
        "certifications": json.loads(resume.certifications) if resume.certifications else [],
        "skills": skills,
        "technical_skills": [s for s in skills if s["category"] == "technical"],
        "soft_skills": [s for s in skills if s["category"] == "soft"],
    }
    if include_text:
        data["extracted_text_preview"] = (resume.extracted_text or "")[:1500]
    return data


@resume_bp.post("/resume/upload")
@jwt_required()
def upload_resume():
    user = _current_user()
    if not user:
        return jsonify({"error": "User not found."}), 404

    if "file" not in request.files:
        return jsonify({"error": "No resume file provided."}), 400
    file = request.files["file"]
    if not file or not file.filename:
        return jsonify({"error": "No file selected."}), 400
    if not allowed_file(file.filename):
        return jsonify({"error": "Only PDF and DOCX files are supported."}), 400

    filename = secure_filename(file.filename)
    name, ext = os.path.splitext(filename)
    ts = datetime.utcnow().strftime("%Y%m%d%H%M%S")
    stored_name = f"{user.id}_{ts}_{name[:50]}{ext.lower()}"
    upload_dir = current_app.config["UPLOAD_FOLDER"]
    os.makedirs(upload_dir, exist_ok=True)
    save_path = os.path.join(upload_dir, stored_name)
    file.save(save_path)

    try:
        parsed = parse_resume(save_path)
    except Exception as e:
        try:
            os.remove(save_path)
        except OSError:
            pass
        return jsonify({"error": f"Failed to parse resume: {str(e)}"}), 400

    text = parsed.get("text", "")
    if not text.strip():
        try:
            os.remove(save_path)
        except OSError:
            pass
        return jsonify({"error": "Could not extract readable text from the resume. Please upload a text-based PDF or DOCX."}), 400

    detected = extract_skills(text)

    resume = Resume(
        user_id=user.id,
        filename=filename,
        file_path=save_path,
        extracted_text=text,
        education=json.dumps(parsed.get("education", [])),
        projects=json.dumps(parsed.get("projects", [])),
        certifications=json.dumps(parsed.get("certifications", [])),
    )
    db.session.add(resume)
    db.session.flush()

    # map skill names to Skill rows (seed ensures they exist, but be safe)
    skill_map = {s.name.lower(): s for s in Skill.query.all()}
    for item in detected:
        skill = skill_map.get(item["name"].lower())
        if not skill:
            skill = Skill(name=item["name"], category=item.get("category", "technical"), aliases=json.dumps([item["name"].lower()]))
            db.session.add(skill)
            db.session.flush()
            skill_map[skill.name.lower()] = skill
        db.session.add(StudentSkill(user_id=user.id, resume_id=resume.id, skill_id=skill.id, confidence=item.get("confidence", 1.0), source="resume"))

    db.session.commit()

    return jsonify({
        "message": "Resume uploaded and analyzed successfully.",
        "resume": _resume_to_dict(resume, include_text=True),
    }), 201


@resume_bp.get("/resume/analysis")
@jwt_required()
def get_resume_analysis():
    user = _current_user()
    if not user:
        return jsonify({"error": "User not found."}), 404
    resume = Resume.query.filter_by(user_id=user.id).order_by(Resume.uploaded_at.desc()).first()
    if not resume:
        return jsonify({"error": "No resume found. Please upload a resume first."}), 404
    return jsonify({"resume": _resume_to_dict(resume, include_text=True)})
