from flask import Blueprint, render_template, request, redirect, url_for, flash
from app.extensions import db
from app.models.campus import LostFound, Notice
from app.utils.helpers import login_required, get_current_user

campus_bp = Blueprint("campus", __name__)

@campus_bp.route("/lost-found", methods=["GET", "POST"])
@login_required
def lost_found():
    user = get_current_user()
    if request.method == "POST":
        item_name = request.form.get("item_name", "").strip()
        status = request.form.get("status", "Lost")
        location = request.form.get("location", "").strip()
        description = request.form.get("description", "").strip()
        if item_name and location:
            db.session.add(LostFound(user_id=user.id, item_name=item_name, status=status, location=location, description=description))
            db.session.commit()
            flash("Item reported on Lost & Found board.", "success")
            return redirect(url_for("campus.lost_found"))

    items = LostFound.query.order_by(LostFound.created_at.desc()).all()
    return render_template("campus/lost_found.html", items=items)

@campus_bp.route("/lost-found/resolve/<int:item_id>", methods=["POST"])
@login_required
def resolve_item(item_id):
    user = get_current_user()
    item = db.get_or_404(LostFound, item_id)
    if item.user_id == user.id or user.role in ("admin", "faculty"):
        item.status = "Resolved"
        db.session.commit()
        flash("Item marked as Resolved!", "success")
    return redirect(url_for("campus.lost_found"))

@campus_bp.route("/notices")
@login_required
def notices():
    all_notices = Notice.query.order_by(Notice.created_at.desc()).all()
    return render_template("campus/notices.html", notices=all_notices)
