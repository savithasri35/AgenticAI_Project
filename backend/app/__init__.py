from flask import Flask, jsonify
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from .config import Config
from .models import db


jwt = JWTManager()


def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    db.init_app(app)
    jwt.init_app(app)
    origins = app.config.get("CORS_ORIGINS", "*")
    if isinstance(origins, str) and origins != "*":
        origins = [o.strip() for o in origins.split(",") if o.strip()]
    CORS(app, resources={r"/api/*": {"origins": origins}}, supports_credentials=True)

    from .routes.auth import auth_bp
    from .routes.profile import profile_bp
    from .routes.resume import resume_bp
    from .routes.careers import careers_bp
    from .routes.analysis import analysis_bp
    from .routes.roadmap import roadmap_bp
    from .routes.resources import resources_bp
    from .routes.quiz import quiz_bp
    from .routes.report import report_bp
    from .routes.dashboard import dashboard_bp

    app.register_blueprint(auth_bp, url_prefix="/api")
    app.register_blueprint(profile_bp, url_prefix="/api")
    app.register_blueprint(resume_bp, url_prefix="/api")
    app.register_blueprint(careers_bp, url_prefix="/api")
    app.register_blueprint(analysis_bp, url_prefix="/api")
    app.register_blueprint(roadmap_bp, url_prefix="/api")
    app.register_blueprint(resources_bp, url_prefix="/api")
    app.register_blueprint(quiz_bp, url_prefix="/api")
    app.register_blueprint(report_bp, url_prefix="/api")
    app.register_blueprint(dashboard_bp, url_prefix="/api")

    @app.get("/api/health")
    def health():
        return jsonify({"status": "ok", "app": "SkillBridge AI"})

    @app.errorhandler(413)
    def too_large(_e):
        return jsonify({"error": "File too large. Max size is 5MB."}), 413

    with app.app_context():
        db.create_all()
        from .services.seed import seed_data
        seed_data()

    return app
