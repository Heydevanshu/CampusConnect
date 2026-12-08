from flask import Blueprint, render_template, request, redirect, url_for, flash
from app.extensions import db
from app.models.campus import Notice
from app.models.post import Post
from app.models.user import User
from app.utils.helpers import login_required, admin_required, get_current_user

admin_bp = Blueprint("admin", __name__)

@admin_bp.route("/admin")
@login_required
@admin_required
def panel():
    posts = Post.query.order_by(Post.created_at.desc()).all()
    notices = Notice.query.order_by(Notice.created_at.desc()).all()
    users_count = User.query.count()
    return render_template("admin/admin_panel.html", posts=posts, notices=notices, users_count=users_count)

@admin_bp.route("/admin/notice", methods=["POST"])
@login_required
@admin_required
def post_notice():
    user = get_current_user()
    title = request.form.get("title", "").strip()
    content = request.form.get("content", "").strip()
    if title and content:
        db.session.add(Notice(author_id=user.id, title=title, content=content))
        db.session.commit()
        flash("Official campus notice published!", "success")
    return redirect(url_for("admin.panel"))

@admin_bp.route("/admin/delete-post/<int:post_id>", methods=["POST"])
@login_required
@admin_required
def delete_post(post_id):
    post = db.get_or_404(Post, post_id)
    db.session.delete(post)
    db.session.commit()
    flash("Post removed by moderator.", "info")
    return redirect(url_for("admin.panel"))
