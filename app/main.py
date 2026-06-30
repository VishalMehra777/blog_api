from fastapi import FastAPI
from app.core.database import engine
from app.models.models import Base
from app.routers import users, posts, tags, comments

# Create all tables (for dev — in production use Alembic migrations)
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Blog Posts API",
    description="""
A RESTful Blog API built with **FastAPI + SQLAlchemy + SQLite**.

## Features
- 📝 Full CRUD for posts with automatic slug generation
- 👤 User management with cascade delete
- 🏷️ Tags (many-to-many relationship with posts)
- 💬 Comments on published posts
- 🔍 Filter posts by tag, author, published status, and keyword search
- 📄 Pagination on list endpoints

## Concepts Demonstrated
- SQLAlchemy ORM (one-to-many, many-to-many)
- Pydantic v2 schemas (request validation, response models)
- Dependency injection (`get_db`)
- `PATCH` vs `PUT` for partial updates
- Cascade deletes
- Alembic migrations (see `alembic/` folder)
    """,
    version="1.0.0",
)

app.include_router(users.router)
app.include_router(posts.router)
app.include_router(tags.router)
app.include_router(comments.router)


@app.get("/", tags=["Health"])
def root():
    return {"status": "ok", "message": "Blog API is running. Visit /docs for the interactive API explorer."}
