import json
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.models import db, User, QuizQuestion, QuizAttempt, SkillGapAnalysis

quiz_bp = Blueprint("quiz", __name__)


def _current_user():
    uid = get_jwt_identity()
    return User.query.get(int(uid))


@quiz_bp.get("/quiz/questions")
@jwt_required()
def get_questions():
    user = _current_user()
    if not user:
        return jsonify({"error": "User not found."}), 404

    skill = (request.args.get("skill") or "").strip()
    difficulty = (request.args.get("difficulty") or "Beginner").strip().capitalize()
    if difficulty not in ("Beginner", "Intermediate", "Advanced"):
        difficulty = "Beginner"
    try:
        limit = int(request.args.get("limit", 10))
    except ValueError:
        limit = 10
    limit = max(1, min(limit, 20))

    query = QuizQuestion.query
    if skill:
        query = query.filter(QuizQuestion.skill_name.ilike(skill))
    else:
        # pick a missing skill from latest analysis if available
        analysis = SkillGapAnalysis.query.filter_by(user_id=user.id).order_by(SkillGapAnalysis.created_at.desc()).first()
        if analysis and analysis.missing_skills:
            missing = json.loads(analysis.missing_skills)
            if missing:
                skill = missing[0].get("name", "")
                if skill:
                    query = query.filter(QuizQuestion.skill_name.ilike(skill))

    # try requested difficulty first, fallback to any
    questions = query.filter_by(difficulty=difficulty).limit(limit).all()
    if len(questions) < limit:
        more = query.filter(QuizQuestion.difficulty != difficulty).limit(limit - len(questions)).all()
        questions.extend(more)

    # if still none (skill filter too narrow), fallback to any questions
    if not questions:
        questions = QuizQuestion.query.limit(limit).all()
        skill = skill or (questions[0].skill_name if questions else "")

    return jsonify({
        "skill": skill or "General",
        "difficulty": difficulty,
        "questions": [
            {
                "id": q.id,
                "skill_name": q.skill_name,
                "difficulty": q.difficulty,
                "question": q.question,
                "options": json.loads(q.options),
            } for q in questions
        ]
    })


@quiz_bp.post("/quiz/submit")
@jwt_required()
def submit_quiz():
    user = _current_user()
    if not user:
        return jsonify({"error": "User not found."}), 404
    data = request.get_json() or {}
    answers = data.get("answers") or []  # [{question_id, selected_option}]
    if not isinstance(answers, list) or not answers:
        return jsonify({"error": "Answers are required."}), 400

    results = []
    score = 0
    total = 0
    skill_name = None
    difficulty = "Beginner"

    for ans in answers:
        qid = ans.get("question_id")
        try:
            selected = int(ans.get("selected_option"))
        except (TypeError, ValueError):
            selected = -1
        q = QuizQuestion.query.get(int(qid)) if qid else None
        if not q:
            continue
        total += 1
        skill_name = skill_name or q.skill_name
        difficulty = q.difficulty or difficulty
        correct = selected == q.correct_option
        if correct:
            score += 1
        results.append({
            "question_id": q.id,
            "question": q.question,
            "options": json.loads(q.options),
            "selected_option": selected,
            "correct_option": q.correct_option,
            "is_correct": correct,
            "explanation": q.explanation,
        })

    if total == 0:
        return jsonify({"error": "No valid questions submitted."}), 400

    attempt = QuizAttempt(
        user_id=user.id,
        skill_name=skill_name or "General",
        difficulty=difficulty,
        score=score,
        total=total,
        answers=json.dumps(answers),
    )
    db.session.add(attempt)
    db.session.commit()

    percentage = round((score / total) * 100, 1)
    return jsonify({
        "message": "Quiz submitted.",
        "attempt": {
            "id": attempt.id,
            "skill_name": attempt.skill_name,
            "difficulty": attempt.difficulty,
            "score": score,
            "total": total,
            "percentage": percentage,
            "created_at": attempt.created_at.isoformat() if attempt.created_at else None,
        },
        "results": results,
        "note": "Quiz results are for self-assessment only and are not proof of professional competency."
    })


@quiz_bp.get("/quiz/history")
@jwt_required()
def quiz_history():
    user = _current_user()
    if not user:
        return jsonify({"error": "User not found."}), 404
    attempts = QuizAttempt.query.filter_by(user_id=user.id).order_by(QuizAttempt.created_at.desc()).limit(20).all()
    return jsonify({
        "history": [
            {
                "id": a.id,
                "skill_name": a.skill_name,
                "difficulty": a.difficulty,
                "score": a.score,
                "total": a.total,
                "percentage": round((a.score / a.total) * 100, 1) if a.total else 0,
                "created_at": a.created_at.isoformat() if a.created_at else None,
            } for a in attempts
        ]
    })
