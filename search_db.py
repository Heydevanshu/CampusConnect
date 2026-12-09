from app import create_app
from app.models import User, LostFound, TeamPost, Notice

app = create_app()
with app.app_context():
    q = input("Enrollment / Name / 'lost' / 'teams' / 'notices' likho: ").strip()
    if q.lower() == "lost":
        for i in LostFound.query.all():
            print(f"{i.id} | {i.item_name} | {i.status} | {i.location} | By: {i.reporter.name}")
    elif q.lower() == "teams":
        for t in TeamPost.query.all():
            print(f"{t.id} | {t.title} | Skills: {t.skills_needed} | By: {t.author.name}")
    elif q.lower() == "notices":
        for n in Notice.query.all():
            print(f"{n.id} | {n.title} | By: {n.author.name}")
    else:
        users = User.query.filter((User.enrollment_no.ilike(f"%{q}%")) | (User.name.ilike(f"%{q}%"))).all()
        for u in users:
            print(f"\nUser: {u.name} ({u.enrollment_no}) | {u.branch} {u.year} Yr | Role: {u.role}")
            for p in u.posts:
                print(f"  -> [{p.tag}] {p.content[:50]}")
