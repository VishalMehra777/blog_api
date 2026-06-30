# Blog Posts API — FastAPI + SQLAlchemy + Alembic

A fully functional Blog REST API designed to teach core backend concepts.

## Tech Stack
- **FastAPI** — routing, dependency injection, request validation
- **SQLAlchemy ORM** — models, sessions, relationships
- **SQLite** — database (swap to PostgreSQL with one URL change)
- **Alembic** — database migrations
- **Pydantic v2** — schemas for input validation and response shaping

---

## Project Structure

```
blog_api/
├── app/
│   ├── main.py               # App entry point, router registration
│   ├── core/
│   │   └── database.py       # Engine, SessionLocal, Base, get_db()
│   ├── models/
│   │   └── models.py         # SQLAlchemy ORM models
│   ├── schemas/
│   │   └── schemas.py        # Pydantic v2 schemas
│   └── routers/
│       ├── users.py
│       ├── posts.py          # CRUD + filtering + slug generation
│       ├── tags.py
│       └── comments.py
├── alembic/                  # Migration environment
│   ├── env.py
│   └── versions/             # Auto-generated migration files
├── alembic.ini
└── seed.py                   # Sample data loader
```

---

## Setup & Run

```bash
# 1. Install dependencies
pip install fastapi uvicorn sqlalchemy alembic pydantic

# 2. Apply migrations (creates blog.db)
alembic upgrade head

# 3. (Optional) Seed with sample data
python seed.py

# 4. Start the server
uvicorn app.main:app --reload

# 5. Open the interactive API explorer
open http://localhost:8000/docs
```

---

## API Endpoints

### Posts
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/posts/` | List posts (filter by published, author, tag, search) |
| POST | `/posts/` | Create a post |
| GET | `/posts/{slug}` | Get a post by slug |
| PATCH | `/posts/{id}` | Partially update a post |
| DELETE | `/posts/{id}` | Delete a post |
| PATCH | `/posts/{id}/publish` | Toggle published status |

### Users
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/users/` | Create user |
| GET | `/users/` | List users |
| GET | `/users/{id}` | Get user |
| DELETE | `/users/{id}` | Delete user (cascades posts) |

### Tags
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/tags/` | Create tag |
| GET | `/tags/` | List tags |
| DELETE | `/tags/{id}` | Delete tag |

### Comments
| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/posts/{id}/comments` | Add comment |
| GET | `/posts/{id}/comments` | List comments |
| DELETE | `/comments/{id}` | Delete comment |

---

## Alembic Cheat Sheet

```bash
# Generate a new migration after changing models
alembic revision --autogenerate -m "add_column_x"

# Apply all pending migrations
alembic upgrade head

# Downgrade one step
alembic downgrade -1

# See migration history
alembic history

# Check current revision
alembic current
```

---

## Key Concepts Demonstrated

### 1. Dependency Injection (`get_db`)
```python
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.get("/posts/")
def list_posts(db: Session = Depends(get_db)):
    ...
```

### 2. One-to-Many Relationship
```python
class User(Base):
    posts = relationship("Post", back_populates="author", cascade="all, delete-orphan")

class Post(Base):
    author_id = Column(Integer, ForeignKey("users.id"))
    author = relationship("User", back_populates="posts")
```

### 3. Many-to-Many (Posts ↔ Tags via PostTag)
```python
class Post(Base):
    tags = relationship("Tag", secondary="post_tags", back_populates="posts")
```

### 4. Separating ORM Models from Pydantic Schemas
- `models/models.py` — what the DB looks like
- `schemas/schemas.py` — what the API accepts and returns
- `model_config = {"from_attributes": True}` — bridges them

### 5. Filtering & Pagination
```python
@router.get("/posts/")
def list_posts(
    published: Optional[bool] = Query(None),
    tag: Optional[str] = Query(None),
    search: Optional[str] = Query(None),
    skip: int = 0, limit: int = 10,
    db: Session = Depends(get_db),
):
    query = db.query(Post)
    if published is not None:
        query = query.filter(Post.published == published)
    ...
    total = query.count()
    results = query.offset(skip).limit(limit).all()
```
Start the FastAPI server using .venv\Scripts\uvicorn.exe app.main:app --reload.
Run the PyQt6 application using .venv\Scripts\python.exe ui/main.py.