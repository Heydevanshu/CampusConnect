from flask import Blueprint, render_template, request, redirect, url_for, flash
from app.extensions import db
from app.models.post import Post, Comment, Like
from app.models.user import User, Notification
from app.utils.helpers import login_required, get_current_user, save_uploaded_image

feed_bp = Blueprint("feed", __name__)

@feed_bp.route("/")
def home():
    if get_current_user():
        return redirect(url_for("feed.index"))
    return redirect(url_for("auth.login"))

@feed_bp.route("/feed")
@login_required
def index():
    tag_filter = request.args.get("tag", "").strip()
    query = Post.query.order_by(Post.created_at.desc())
    if tag_filter:
        query = query.filter_by(tag=tag_filter)
    posts = query.all()
    mentors = [u for u in User.query.all() if u.total_upvotes >= 10][:5]
    return render_template("feed/feed.html", posts=posts, active_tag=tag_filter, mentors=mentors)

@feed_bp.route("/feed/create", methods=["POST"])
@login_required
def create_post():
    user = get_current_user()
    content = request.form.get("content", "").strip()
    tag = request.form.get("tag", "#General")
    is_anonymous = bool(request.form.get("is_anonymous"))
    image_file = request.files.get("image")

    if not content:
        flash("Post content cannot be empty.", "warning")
        return redirect(url_for("feed.index"))

    image_filename = save_uploaded_image(image_file)
    post = Post(
        user_id=user.id,
        content=content,
        tag=tag,
        image_path=image_filename,
        is_anonymous=is_anonymous
    )
    db.session.add(post)
    db.session.commit()
    flash("Post published to campus feed!", "success")
    return redirect(url_for("feed.index"))

@feed_bp.route("/feed/like/<int:post_id>", methods=["POST"])
@login_required
def like_post(post_id):
    user = get_current_user()
    post = db.get_or_404(Post, post_id)
    existing = Like.query.filter_by(post_id=post.id, user_id=user.id).first()

    if existing:
        db.session.delete(existing)
    else:
        db.session.add(Like(post_id=post.id, user_id=user.id))
        if post.user_id != user.id:
            db.session.add(Notification(user_id=post.user_id, message=f"{user.name} upvoted your {post.tag} post."))
    db.session.commit()
    return redirect(request.referrer or url_for("feed.index"))

@feed_bp.route("/feed/comment/<int:post_id>", methods=["POST"])
@login_required
def add_comment(post_id):
    user = get_current_user()
    post = db.get_or_404(Post, post_id)
    text = request.form.get("comment_text", "").strip()
    if text:
        db.session.add(Comment(post_id=post.id, user_id=user.id, comment_text=text))
        if post.user_id != user.id:
            db.session.add(Notification(user_id=post.user_id, message=f"{user.name} commented on your post."))
        db.session.commit()
    return redirect(request.referrer or url_for("feed.index"))
