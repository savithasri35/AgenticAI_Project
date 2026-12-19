from datetime import datetime
from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()


class User(db.Model):
    __tablename__ = "users"
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    profile = db.relationship("StudentProfile", back_populates="user", uselist=False, cascade="all, delete-orphan")
    resumes = db.relationship("Resume", back_populates="user", cascade="all, delete-orphan")
    analyses = db.relationship("SkillGapAnalysis", back_populates="user", cascade="all, delete-orphan")
    quiz_attempts = db.relationship("QuizAttempt", back_populates="user", cascade="all, delete-orphan")


class StudentProfile(db.Model):
    __tablename__ = "student_profiles"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, unique=True)
    full_name = db.Column(db.String(120), nullable=False)
    college_name = db.Column(db.String(200))
    department = db.Column(db.String(120))
    graduation_year = db.Column(db.Integer)
    career_interests = db.Column(db.String(300))
    target_role_id = db.Column(db.Integer, db.ForeignKey("career_roles.id"))

    user = db.relationship("User", back_populates="profile")
    target_role = db.relationship("CareerRole")


class Resume(db.Model):
    __tablename__ = "resumes"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    filename = db.Column(db.String(255), nullable=False)
    file_path = db.Column(db.String(500), nullable=False)
    extracted_text = db.Column(db.Text)
    education = db.Column(db.Text)  # JSON string
    projects = db.Column(db.Text)   # JSON string
    certifications = db.Column(db.Text)  # JSON string
    uploaded_at = db.Column(db.DateTime, default=datetime.utcnow)

    user = db.relationship("User", back_populates="resumes")
    student_skills = db.relationship("StudentSkill", back_populates="resume", cascade="all, delete-orphan")


class Skill(db.Model):
    __tablename__ = "skills"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), unique=True, nullable=False, index=True)
    category = db.Column(db.String(50), default="technical")  # technical/soft
    aliases = db.Column(db.Text)  # JSON list string

    role_links = db.relationship("RoleSkill", back_populates="skill", cascade="all, delete-orphan")


class StudentSkill(db.Model):
    __tablename__ = "student_skills"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    resume_id = db.Column(db.Integer, db.ForeignKey("resumes.id"), nullable=False, index=True)
    skill_id = db.Column(db.Integer, db.ForeignKey("skills.id"), nullable=False)
    confidence = db.Column(db.Float, default=1.0)
    source = db.Column(db.String(50), default="resume")

    __table_args__ = (db.UniqueConstraint("resume_id", "skill_id", name="uq_resume_skill"),)

    resume = db.relationship("Resume", back_populates="student_skills")
    skill = db.relationship("Skill")


class CareerRole(db.Model):
    __tablename__ = "career_roles"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), unique=True, nullable=False)
    description = db.Column(db.Text)
    recommended_projects = db.Column(db.Text)  # JSON

    role_skills = db.relationship("RoleSkill", back_populates="role", cascade="all, delete-orphan")


class RoleSkill(db.Model):
    __tablename__ = "role_skills"
    id = db.Column(db.Integer, primary_key=True)
    role_id = db.Column(db.Integer, db.ForeignKey("career_roles.id"), nullable=False, index=True)
    skill_id = db.Column(db.Integer, db.ForeignKey("skills.id"), nullable=False, index=True)
    importance_weight = db.Column(db.Float, default=1.0)
    is_required = db.Column(db.Boolean, default=True)

    __table_args__ = (db.UniqueConstraint("role_id", "skill_id", name="uq_role_skill"),)

    role = db.relationship("CareerRole", back_populates="role_skills")
    skill = db.relationship("Skill", back_populates="role_links")


class SkillGapAnalysis(db.Model):
    __tablename__ = "skill_gap_analyses"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    resume_id = db.Column(db.Integer, db.ForeignKey("resumes.id"), nullable=False)
    role_id = db.Column(db.Integer, db.ForeignKey("career_roles.id"), nullable=False)
    match_percentage = db.Column(db.Float, nullable=False)
    matched_skills = db.Column(db.Text)  # JSON
    missing_skills = db.Column(db.Text)  # JSON
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    user = db.relationship("User", back_populates="analyses")
    role = db.relationship("CareerRole")
    resume = db.relationship("Resume")
    roadmap = db.relationship("LearningRoadmap", back_populates="analysis", uselist=False, cascade="all, delete-orphan")


class LearningRoadmap(db.Model):
    __tablename__ = "learning_roadmaps"
    id = db.Column(db.Integer, primary_key=True)
    analysis_id = db.Column(db.Integer, db.ForeignKey("skill_gap_analyses.id"), nullable=False, unique=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    role_id = db.Column(db.Integer, db.ForeignKey("career_roles.id"), nullable=False)
    title = db.Column(db.String(200))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    analysis = db.relationship("SkillGapAnalysis", back_populates="roadmap")
    tasks = db.relationship("RoadmapTask", back_populates="roadmap", cascade="all, delete-orphan", order_by="RoadmapTask.week_start")


class RoadmapTask(db.Model):
    __tablename__ = "roadmap_tasks"
    id = db.Column(db.Integer, primary_key=True)
    roadmap_id = db.Column(db.Integer, db.ForeignKey("learning_roadmaps.id"), nullable=False, index=True)
    skill_name = db.Column(db.String(100), nullable=False)
    week_start = db.Column(db.Integer, default=1)
    week_end = db.Column(db.Integer, default=1)
    objectives = db.Column(db.Text)  # JSON
    resources = db.Column(db.Text)  # JSON
    exercises = db.Column(db.Text)  # JSON
    mini_project = db.Column(db.String(255))
    estimated_hours = db.Column(db.Integer, default=6)
    status = db.Column(db.String(20), default="pending")  # pending/completed

    roadmap = db.relationship("LearningRoadmap", back_populates="tasks")


class Course(db.Model):
    __tablename__ = "courses"
    id = db.Column(db.Integer, primary_key=True)
    skill_name = db.Column(db.String(100), index=True, nullable=False)
    title = db.Column(db.String(200), nullable=False)
    platform = db.Column(db.String(100), nullable=False)
    url = db.Column(db.String(500), nullable=False)
    difficulty = db.Column(db.String(50), default="Beginner")
    duration = db.Column(db.String(50), default="Self-paced")


class Project(db.Model):
    __tablename__ = "projects"
    id = db.Column(db.Integer, primary_key=True)
    role_name = db.Column(db.String(120), index=True, nullable=False)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text)
    difficulty = db.Column(db.String(50), default="Beginner")
    required_skills = db.Column(db.Text)  # JSON
    learning_outcomes = db.Column(db.Text)  # JSON


class QuizQuestion(db.Model):
    __tablename__ = "quiz_questions"
    id = db.Column(db.Integer, primary_key=True)
    skill_name = db.Column(db.String(100), index=True, nullable=False)
    difficulty = db.Column(db.String(20), default="Beginner")
    question = db.Column(db.Text, nullable=False)
    options = db.Column(db.Text, nullable=False)  # JSON list
    correct_option = db.Column(db.Integer, nullable=False)  # index
    explanation = db.Column(db.Text)


class QuizAttempt(db.Model):
    __tablename__ = "quiz_attempts"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False, index=True)
    skill_name = db.Column(db.String(100), nullable=False)
    difficulty = db.Column(db.String(20), default="Beginner")
    score = db.Column(db.Integer, nullable=False)
    total = db.Column(db.Integer, nullable=False)
    answers = db.Column(db.Text)  # JSON
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    user = db.relationship("User", back_populates="quiz_attempts")
