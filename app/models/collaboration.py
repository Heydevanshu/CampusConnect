from datetime import datetime
from app.extensions import db

class TeamPost(db.Model):
    __tablename__ = "team_posts"
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    title = db.Column(db.String(150), nullable=False)
    skills_needed = db.Column(db.String(150), nullable=False)
    description = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    author = db.relationship("User", lazy=True)
    requests = db.relationship("TeamRequest", backref="team_post", lazy=True, cascade="all, delete-orphan")

class TeamRequest(db.Model):
    __tablename__ = "team_requests"
    id = db.Column(db.Integer, primary_key=True)
    team_post_id = db.Column(db.Integer, db.ForeignKey("team_posts.id"), nullable=False)
    sender_id = db.Column(db.Integer, db.ForeignKey("users.id"), nullable=False)
    message = db.Column(db.String(255), nullable=False)
    status = db.Column(db.String(20), default="Pending")

    sender = db.relationship("User", lazy=True)
