from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from app.core.database import get_db
from app.models.models import Post, Tag
from app.schemas.schemas import PostCreate, PostUpdate, PostOut, PostSummaryOut, PaginatedPosts
import re

router = APIRouter(prefix="/posts", tags=["Posts"])


def slugify(text: str) -> str:
    """Convert a title into a URL-friendly slug."""
    text = text.lower().strip()
    text = re.sub(r"[^\w\s-]", "", text)
    text = re.sub(r"[\s_-]+", "-", text)
    return text


def make_unique_slug(db: Session, title: str, exclude_id: int = None) -> str:
    """Generate a slug and append a counter if it already exists."""
    base = slugify(title)
    slug = base
    counter = 1
    while True:
        query = db.query(Post).filter(Post.slug == slug)
        if exclude_id:
            query = query.filter(Post.id != exclude_id)
        if not query.first():
            return slug
        slug = f"{base}-{counter}"
        counter += 1


# ── Create ─────────────────────────────────────────────────────────────────────

@router.post("/", response_model=PostOut, status_code=status.HTTP_201_CREATED)
def create_post(post: PostCreate, db: Session = Depends(get_db)):
    """
    Create a new blog post.
    - Automatically generates a unique slug from the title.
    - Accepts a list of tag_ids to associate with the post.
    """
    from app.models.models import User
    author = db.query(User).filter(User.id == post.author_id).first()
    if not author:
        raise HTTPException(status_code=404, detail="Author not found")

    slug = make_unique_slug(db, post.title)

    # Resolve tags
    tags = []
    if post.tag_ids:
        tags = db.query(Tag).filter(Tag.id.in_(post.tag_ids)).all()
        if len(tags) != len(post.tag_ids):
            raise HTTPException(status_code=400, detail="One or more tag IDs are invalid")

    post_data = post.model_dump(exclude={"tag_ids"})
    db_post = Post(**post_data, slug=slug, tags=tags)
    db.add(db_post)
    db.commit()
    db.refresh(db_post)
    return db_post


# ── List / Filter ──────────────────────────────────────────────────────────────

@router.get("/", response_model=PaginatedPosts)
def list_posts(
    skip: int = Query(0, ge=0, description="Records to skip"),
    limit: int = Query(10, ge=1, le=100, description="Max records to return"),
    published: Optional[bool] = Query(None, description="Filter by published status"),
    author_id: Optional[int] = Query(None, description="Filter by author"),
    tag: Optional[str] = Query(None, description="Filter by tag name"),
    search: Optional[str] = Query(None, description="Search in title or summary"),
    db: Session = Depends(get_db),
):
    """
    List posts with optional filters:
    - `published` — true/false
    - `author_id` — filter by user
    - `tag` — filter by tag name
    - `search` — keyword search in title/summary
    """
    query = db.query(Post)

    if published is not None:
        query = query.filter(Post.published == published)
    if author_id is not None:
        query = query.filter(Post.author_id == author_id)
    if tag:
        query = query.join(Post.tags).filter(Tag.name == tag)
    if search:
        pattern = f"%{search}%"
        query = query.filter(
            Post.title.ilike(pattern) | Post.summary.ilike(pattern)
        )

    total = query.count()
    results = query.order_by(Post.created_at.desc()).offset(skip).limit(limit).all()

    return {"total": total, "skip": skip, "limit": limit, "results": results}


# ── Get Single ─────────────────────────────────────────────────────────────────

@router.get("/{slug}", response_model=PostOut)
def get_post(slug: str, db: Session = Depends(get_db)):
    """Get a single post by slug (includes comments and tags)."""
    post = db.query(Post).filter(Post.slug == slug).first()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    return post


# ── Update ─────────────────────────────────────────────────────────────────────

@router.patch("/{post_id}", response_model=PostOut)
def update_post(post_id: int, updates: PostUpdate, db: Session = Depends(get_db)):
    """
    Partially update a post.
    - If title changes, a new slug is generated.
    - Pass tag_ids to replace the post's tags.
    """
    post = db.query(Post).filter(Post.id == post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")

    update_data = updates.model_dump(exclude_unset=True, exclude={"tag_ids"})

    if "title" in update_data:
        update_data["slug"] = make_unique_slug(db, update_data["title"], exclude_id=post_id)

    for field, value in update_data.items():
        setattr(post, field, value)

    if updates.tag_ids is not None:
        tags = db.query(Tag).filter(Tag.id.in_(updates.tag_ids)).all()
        if len(tags) != len(updates.tag_ids):
            raise HTTPException(status_code=400, detail="One or more tag IDs are invalid")
        post.tags = tags

    db.commit()
    db.refresh(post)
    return post


# ── Delete ─────────────────────────────────────────────────────────────────────

@router.delete("/{post_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_post(post_id: int, db: Session = Depends(get_db)):
    """Delete a post (cascades to its comments)."""
    post = db.query(Post).filter(Post.id == post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    db.delete(post)
    db.commit()


# ── Publish / Unpublish ────────────────────────────────────────────────────────

@router.patch("/{post_id}/publish", response_model=PostOut)
def toggle_publish(post_id: int, db: Session = Depends(get_db)):
    """Toggle the published status of a post."""
    post = db.query(Post).filter(Post.id == post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="Post not found")
    post.published = not post.published
    db.commit()
    db.refresh(post)
    return post
