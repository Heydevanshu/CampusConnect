from flask import Blueprint, render_template, request, redirect, url_for, flash
from sqlalchemy import or_
from app.extensions import db
from app.models.campus import LostFound, Notice
from app.utils.helpers import login_required, get_current_user

campus_bp = Blueprint("campus", __name__)

@campus_bp.route("/lost-found", methods=["GET", "POST"])
@login_required
def lost_found():
    user = get_current_user()
    if request.method == "POST":
        name = request.form.get("item_name", "").strip()
        loc = request.form.get("location", "").strip()
        if name and loc:
            db.session.add(LostFound(user_id=user.id, item_name=name, status=request.form.get("status", "Lost"), location=loc, description=request.form.get("description", "").strip()))
            db.session.commit()
            flash("Item reported!", "success")
            return redirect(url_for("campus.lost_found"))

    search_query = request.args.get("q", "").strip()
    query = LostFound.query.order_by(LostFound.created_at.desc())
    if search_query:
        pattern = f"%{search_query}%"
        query = query.filter(
            or_(
                LostFound.item_name.ilike(pattern),
                LostFound.location.ilike(pattern),
                LostFound.description.ilike(pattern),
            )
        )
    return render_template("campus/lost_found.html", items=query.all(), search_query=search_query)

@campus_bp.route("/lost-found/resolve/<int:item_id>", methods=["POST"])
@login_required
def resolve_item(item_id):
    user = get_current_user()
    item = db.get_or_404(LostFound, item_id)
    if item.user_id == user.id or user.role in ("admin", "faculty"):
        item.status = "Resolved"
        db.session.commit()
        flash("Marked as Resolved!", "success")
    return redirect(url_for("campus.lost_found"))

@campus_bp.route("/notices")
@login_required
def notices():
    return render_template("campus/notices.html", notices=Notice.query.order_by(Notice.created_at.desc()).all())
