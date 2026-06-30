from pydantic import BaseModel, EmailStr, field_validator
from typing import Optional, List
from datetime import datetime
import re


# ── Tag Schemas ────────────────────────────────────────────────────────────────

class TagBase(BaseModel):
    name: str

class TagCreate(TagBase):
    pass

class TagOut(TagBase):
    id: int
    model_config = {"from_attributes": True}


# ── User Schemas ───────────────────────────────────────────────────────────────

class UserBase(BaseModel):
    username: str
    email: str
    full_name: Optional[str] = None

class UserCreate(UserBase):
    pass

class UserOut(UserBase):
    id: int
    created_at: datetime
    model_config = {"from_attributes": True}


# ── Comment Schemas ────────────────────────────────────────────────────────────

class CommentBase(BaseModel):
    body: str
    author_name: str

class CommentCreate(CommentBase):
    pass

class CommentOut(CommentBase):
    id: int
    post_id: int
    created_at: datetime
    model_config = {"from_attributes": True}


# ── Post Schemas ───────────────────────────────────────────────────────────────

class PostBase(BaseModel):
    title: str
    summary: Optional[str] = None
    content: str
    published: bool = False

class PostCreate(PostBase):
    author_id: int
    tag_ids: Optional[List[int]] = []

    @field_validator("title")
    @classmethod
    def title_not_empty(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("Title cannot be blank")
        return v.strip()

class PostUpdate(BaseModel):
    title: Optional[str] = None
    summary: Optional[str] = None
    content: Optional[str] = None
    published: Optional[bool] = None
    tag_ids: Optional[List[int]] = None

class PostOut(PostBase):
    id: int
    slug: str
    author_id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    author: UserOut
    tags: List[TagOut] = []
    comments: List[CommentOut] = []
    model_config = {"from_attributes": True}

class PostSummaryOut(PostBase):
    """Lightweight response — no comments, used in list endpoints."""
    id: int
    slug: str
    author: UserOut
    tags: List[TagOut] = []
    created_at: datetime
    model_config = {"from_attributes": True}


# ── Pagination Wrapper ─────────────────────────────────────────────────────────

class PaginatedPosts(BaseModel):
    total: int
    skip: int
    limit: int
    results: List[PostSummaryOut]
