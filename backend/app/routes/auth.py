from flask import Blueprint, request, jsonify
from werkzeug.security import generate_password_hash, check_password_hash
from flask_jwt_extended import create_access_token, jwt_required, get_jwt_identity
from app.models import db, User, StudentProfile

auth_bp = Blueprint("auth", __name__)


def _validate_email(email: str) -> bool:
    return isinstance(email, str) and "@" in email and "." in email and len(email) <= 120


@auth_bp.post("/register")
def register():
    data = request.get_json() or {}
    full_name = (data.get("full_name") or "").strip()
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""
    college_name = (data.get("college_name") or "").strip()
    department = (data.get("department") or "").strip()
    graduation_year = data.get("graduation_year")
    career_interests = (data.get("career_interests") or "").strip()

    if not full_name:
        return jsonify({"error": "Full name is required."}), 400
    if not _validate_email(email):
        return jsonify({"error": "A valid email is required."}), 400
    if len(password) < 6:
        return jsonify({"error": "Password must be at least 6 characters."}), 400
    if User.query.filter_by(email=email).first():
        return jsonify({"error": "Email is already registered."}), 409

    grad_year_int = None
    if graduation_year not in (None, "",):
        try:
            grad_year_int = int(graduation_year)
            if grad_year_int < 1990 or grad_year_int > 2045:
                return jsonify({"error": "Graduation year must be between 1990 and 2045."}), 400
        except ValueError:
            return jsonify({"error": "Graduation year must be a number."}), 400

    user = User(email=email, password_hash=generate_password_hash(password))
    db.session.add(user)
    db.session.flush()

    profile = StudentProfile(
        user_id=user.id,
        full_name=full_name,
        college_name=college_name or None,
        department=department or None,
        graduation_year=grad_year_int,
        career_interests=career_interests or None,
    )
    db.session.add(profile)
    db.session.commit()

    token = create_access_token(identity=str(user.id))
    return jsonify({
        "message": "Registration successful.",
        "access_token": token,
        "user": {
            "id": user.id,
            "email": user.email,
            "full_name": profile.full_name,
        }
    }), 201


@auth_bp.post("/login")
def login():
    data = request.get_json() or {}
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""

    if not email or not password:
        return jsonify({"error": "Email and password are required."}), 400

    user = User.query.filter_by(email=email).first()
    if not user or not check_password_hash(user.password_hash, password):
        return jsonify({"error": "Invalid email or password."}), 401

    token = create_access_token(identity=str(user.id))
    profile = user.profile
    return jsonify({
        "message": "Login successful.",
        "access_token": token,
        "user": {
            "id": user.id,
            "email": user.email,
            "full_name": profile.full_name if profile else "",
        }
    })


@auth_bp.post("/logout")
@jwt_required()
def logout():
    # JWT is stateless; client removes token.
    return jsonify({"message": "Logged out successfully."})
