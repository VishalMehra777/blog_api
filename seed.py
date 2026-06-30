"""
seed.py — Populate the database with sample data for testing.
Run with:  python seed.py
"""
import sys
sys.path.insert(0, ".")

from app.core.database import SessionLocal
from app.models.models import User, Post, Tag, Comment
import re


def slugify(text: str) -> str:
    text = text.lower().strip()
    text = re.sub(r"[^\w\s-]", "", text)
    text = re.sub(r"[\s_-]+", "-", text)
    return text


db = SessionLocal()

# Users
alice = User(username="alice", email="alice@example.com", full_name="Alice Johnson")
bob = User(username="bob", email="bob@example.com", full_name="Bob Smith")
db.add_all([alice, bob])
db.commit()

# Tags
python_tag = Tag(name="python")
fastapi_tag = Tag(name="fastapi")
db_tag = Tag(name="database")
beginner_tag = Tag(name="beginner")
db.add_all([python_tag, fastapi_tag, db_tag, beginner_tag])
db.commit()

# Posts
posts_data = [
    {
        "title": "Getting Started with FastAPI",
        "summary": "A beginner's guide to building APIs with FastAPI.",
        "content": "FastAPI is a modern, fast web framework for Python. In this post we explore routing, Pydantic models, and dependency injection.",
        "published": True,
        "author": alice,
        "tags": [python_tag, fastapi_tag, beginner_tag],
    },
    {
        "title": "SQLAlchemy ORM Explained",
        "summary": "Deep dive into SQLAlchemy ORM patterns.",
        "content": "SQLAlchemy lets you map Python classes to database tables. We cover sessions, relationships, and lazy vs eager loading.",
        "published": True,
        "author": alice,
        "tags": [python_tag, db_tag],
    },
    {
        "title": "Alembic Migrations Step by Step",
        "summary": "How to manage database schema changes with Alembic.",
        "content": "Alembic is the migration tool for SQLAlchemy. We walk through autogenerate, upgrade, and downgrade commands.",
        "published": False,
        "author": bob,
        "tags": [db_tag, fastapi_tag],
    },
]

created_posts = []
for p in posts_data:
    post = Post(
        title=p["title"],
        slug=slugify(p["title"]),
        summary=p["summary"],
        content=p["content"],
        published=p["published"],
        author=p["author"],
        tags=p["tags"],
    )
    db.add(post)
    created_posts.append(post)

db.commit()

# Comments (only on published posts)
comments = [
    Comment(body="Great intro! Really helped me get started.", author_name="Charlie", post=created_posts[0]),
    Comment(body="Could you cover async SQLAlchemy next?", author_name="Diana", post=created_posts[0]),
    Comment(body="The relationship section was super clear.", author_name="Eve", post=created_posts[1]),
]
db.add_all(comments)
db.commit()

print("✅ Database seeded successfully!")
print(f"   {db.query(User).count()} users")
print(f"   {db.query(Post).count()} posts")
print(f"   {db.query(Tag).count()} tags")
print(f"   {db.query(Comment).count()} comments")

db.close()
