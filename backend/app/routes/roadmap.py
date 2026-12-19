import json
from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from app.models import db, User, LearningRoadmap, RoadmapTask, SkillGapAnalysis

roadmap_bp = Blueprint("roadmap", __name__)


def _current_user():
    uid = get_jwt_identity()
    return User.query.get(int(uid))


def _task_to_dict(t: RoadmapTask):
    return {
        "id": t.id,
        "skill_name": t.skill_name,
        "week_start": t.week_start,
        "week_end": t.week_end,
        "objectives": json.loads(t.objectives) if t.objectives else [],
        "resources": json.loads(t.resources) if t.resources else [],
        "exercises": json.loads(t.exercises) if t.exercises else [],
        "mini_project": t.mini_project,
        "estimated_hours": t.estimated_hours,
        "status": t.status,
    }


@roadmap_bp.get("/roadmap")
@jwt_required()
def get_roadmap():
    user = _current_user()
    if not user:
        return jsonify({"error": "User not found."}), 404

    # latest roadmap for user
    roadmap = LearningRoadmap.query.filter_by(user_id=user.id).order_by(LearningRoadmap.created_at.desc()).first()
    if not roadmap:
        return jsonify({"roadmap": None, "message": "No roadmap found. Run a skill gap analysis first."})

    tasks = [_task_to_dict(t) for t in roadmap.tasks]
    completed = sum(1 for t in tasks if t["status"] == "completed")
    total = len(tasks)
    progress = round((completed / total) * 100, 1) if total else 0.0

    role_name = roadmap.analysis.role.name if roadmap.analysis and roadmap.analysis.role else None
    return jsonify({
        "roadmap": {
            "id": roadmap.id,
            "title": roadmap.title,
            "role_name": role_name,
            "created_at": roadmap.created_at.isoformat() if roadmap.created_at else None,
            "progress": {
                "completed_tasks": completed,
                "total_tasks": total,
                "percentage": progress,
            },
            "tasks": tasks,
        }
    })


@roadmap_bp.put("/roadmap/progress")
@jwt_required()
def update_roadmap_progress():
    user = _current_user()
    if not user:
        return jsonify({"error": "User not found."}), 404
    data = request.get_json() or {}
    task_id = data.get("task_id")
    status = data.get("status")
    if not task_id or status not in ("pending", "completed"):
        return jsonify({"error": "task_id and valid status ('pending' or 'completed') are required."}), 400

    task = RoadmapTask.query.get(int(task_id))
    if not task:
        return jsonify({"error": "Task not found."}), 404
    roadmap = LearningRoadmap.query.get(task.roadmap_id)
    if not roadmap or roadmap.user_id != user.id:
        return jsonify({"error": "Not authorized to update this task."}), 403

    task.status = status
    db.session.commit()

    # return updated progress summary
    tasks = RoadmapTask.query.filter_by(roadmap_id=roadmap.id).all()
    completed = sum(1 for t in tasks if t.status == "completed")
    total = len(tasks)
    return jsonify({
        "message": "Roadmap progress updated.",
        "task": _task_to_dict(task),
        "progress": {
            "completed_tasks": completed,
            "total_tasks": total,
            "percentage": round((completed / total) * 100, 1) if total else 0.0,
        }
    })
