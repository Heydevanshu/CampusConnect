from flask import Blueprint, render_template, request, redirect, url_for, flash
from sqlalchemy import or_, and_
from app.extensions import db
from app.models.user import Notification
from app.models import User, Post, Comment, Like, TeamPost, LostFound, Notice
from app.utils.helpers import login_required, get_current_user, save_uploaded_image

feed_bp = Blueprint("feed", __name__)

@feed_bp.route("/")
def home():
    return redirect(url_for("feed.index") if get_current_user() else url_for("auth.login"))

@feed_bp.route("/feed")
@login_required
def index():
    tag_filter = request.args.get("tag", "").strip()
    search_query = request.args.get("q", "").strip()
    query = Post.query.join(User).order_by(Post.created_at.desc())

    if tag_filter:
        query = query.filter(Post.tag == tag_filter)
    if search_query:
        pattern = f"%{search_query}%"
        query = query.filter(
            or_(
                Post.content.ilike(pattern),
                Post.tag.ilike(pattern),
                and_(Post.is_anonymous.is_(False), User.name.ilike(pattern)),
                and_(Post.is_anonymous.is_(False), User.branch.ilike(pattern)),
            )
        )

    posts = query.all()
    latest_notice = Notice.query.order_by(Notice.created_at.desc()).first()
    user = get_current_user()
    stats = {
        "posts": Post.query.filter_by(user_id=user.id).count(),
        "teams": TeamPost.query.filter_by(user_id=user.id).count(),
        "lost": LostFound.query.filter(LostFound.user_id == user.id, LostFound.status != "Resolved").count(),
    }
    return render_template(
        "feed/feed.html",
        posts=posts,
        active_tag=tag_filter,
        search_query=search_query,
        latest_notice=latest_notice,
        stats=stats,
    )

@feed_bp.route("/search")
@login_required
def global_search():
    q = request.args.get("q", "").strip()
    if not q:
        return redirect(url_for("feed.index"))

    pattern = f"%{q}%"
    users = User.query.filter(
        or_(User.name.ilike(pattern), User.branch.ilike(pattern))
    ).all()

    posts = Post.query.join(User).filter(
        or_(
            Post.content.ilike(pattern),
            Post.tag.ilike(pattern),
            and_(Post.is_anonymous.is_(False), User.name.ilike(pattern)),
        )
    ).order_by(Post.created_at.desc()).all()

    teams = TeamPost.query.filter(
        or_(TeamPost.title.ilike(pattern), TeamPost.skills_needed.ilike(pattern), TeamPost.description.ilike(pattern))
    ).order_by(TeamPost.created_at.desc()).all()

    items = LostFound.query.filter(
        or_(LostFound.item_name.ilike(pattern), LostFound.location.ilike(pattern), LostFound.description.ilike(pattern))
    ).order_by(LostFound.created_at.desc()).all()

    notice_body = Notice.content if hasattr(Notice, "content") else Notice.description
    notices = Notice.query.filter(
        or_(Notice.title.ilike(pattern), notice_body.ilike(pattern))
    ).order_by(Notice.created_at.desc()).all()

    return render_template("feed/search.html", q=q, users=users, posts=posts, teams=teams, items=items, notices=notices)

@feed_bp.route("/feed/create", methods=["POST"])
@login_required
def create_post():
    user = get_current_user()
    content = request.form.get("content", "").strip()
    if not content:
        flash("Post cannot be empty.", "warning")
        return redirect(url_for("feed.index"))
    post = Post(
        user_id=user.id,
        content=content,
        tag=request.form.get("tag", "#General"),
        image_path=save_uploaded_image(request.files.get("image")),
        is_anonymous=bool(request.form.get("is_anonymous")),
    )
    db.session.add(post)
    db.session.commit()
    flash("Post published!", "success")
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
