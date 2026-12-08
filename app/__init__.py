import os
from flask import Flask, render_template
from app.config import Config
from app.extensions import db
from app.utils.helpers import get_current_user

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

    db.init_app(app)

    from app import models  # noqa: F401
    with app.app_context():
        db.create_all()

    from app.blueprints.auth.routes import auth_bp
    from app.blueprints.feed.routes import feed_bp
    from app.blueprints.teams.routes import teams_bp
    from app.blueprints.campus.routes import campus_bp
    from app.blueprints.admin.routes import admin_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(feed_bp)
    app.register_blueprint(teams_bp)
    app.register_blueprint(campus_bp)
    app.register_blueprint(admin_bp)

    @app.context_processor
    def inject_user():
        return dict(current_user=get_current_user())

    @app.errorhandler(404)
    def not_found(e):
        return render_template("errors/404.html"), 404

    return app
