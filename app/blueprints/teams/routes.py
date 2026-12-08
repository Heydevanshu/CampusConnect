from flask import Blueprint, render_template, request, redirect, url_for, flash
from app.extensions import db
from app.models.collaboration import TeamPost, TeamRequest
from app.models.user import Notification
from app.utils.helpers import login_required, get_current_user

teams_bp = Blueprint("teams", __name__)

@teams_bp.route("/teams", methods=["GET", "POST"])
@login_required
def team_finder():
    user = get_current_user()
    if request.method == "POST":
        title = request.form.get("title", "").strip()
        skills = request.form.get("skills_needed", "").strip()
        description = request.form.get("description", "").strip()
        if title and skills and description:
            db.session.add(TeamPost(user_id=user.id, title=title, skills_needed=skills, description=description))
            db.session.commit()
            flash("Team requirement posted!", "success")
            return redirect(url_for("teams.team_finder"))

    team_posts = TeamPost.query.order_by(TeamPost.created_at.desc()).all()
    return render_template("teams/team_finder.html", team_posts=team_posts)

@teams_bp.route("/teams/request/<int:team_id>", methods=["POST"])
@login_required
def send_request(team_id):
    user = get_current_user()
    team_post = db.get_or_404(TeamPost, team_id)
    message = request.form.get("message", "Interested in joining your team!").strip()

    existing = TeamRequest.query.filter_by(team_post_id=team_post.id, sender_id=user.id).first()
    if existing:
        flash("You have already sent a join request for this team.", "info")
    else:
        db.session.add(TeamRequest(team_post_id=team_post.id, sender_id=user.id, message=message))
        db.session.add(Notification(user_id=team_post.user_id, message=f"{user.name} requested to join '{team_post.title}'."))
        db.session.commit()
        flash("Join request sent!", "success")
    return redirect(url_for("teams.team_finder"))

@teams_bp.route("/teams/handle/<int:req_id>/<action>", methods=["POST"])
@login_required
def handle_request(req_id, action):
    user = get_current_user()
    req = db.get_or_404(TeamRequest, req_id)
    if req.team_post.user_id == user.id and action in ("Accepted", "Rejected"):
        req.status = action
        db.session.add(Notification(user_id=req.sender_id, message=f"Your request for '{req.team_post.title}' was {action}."))
        db.session.commit()
        flash(f"Request marked as {action}.", "success")
    return redirect(url_for("teams.team_finder"))
