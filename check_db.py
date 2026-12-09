from sqlalchemy import inspect
from app import create_app
from app.extensions import db
from app.models import User, Post, TeamPost, LostFound, Notice

app = create_app()
with app.app_context():
    print("TABLES:", inspect(db.engine).get_table_names())
    print("\n--- USERS ---")
    for u in User.query.all():
        print(u.id, "|", u.name, "|", u.enrollment_no, "|", u.role)
    print("\n--- POSTS ---")
    for p in Post.query.all():
        print(p.id, "|", p.tag, "|", p.content[:40])
