import requests
from typing import List, Dict, Any, Optional

class BlogAPIException(Exception):
    """Custom exception for API errors."""
    def __init__(self, message: str, status_code: Optional[int] = None):
        super().__init__(message)
        self.status_code = status_code


class BlogAPIClient:
    """Client wrapper for the Blog FastAPI backend."""
    
    def __init__(self, base_url: str = "http://127.0.0.1:8000"):
        self.base_url = base_url.rstrip("/")

    def _request(self, method: str, path: str, **kwargs) -> Any:
        url = f"{self.base_url}/{path.lstrip('/')}"
        try:
            response = requests.request(method, url, timeout=10, **kwargs)
            if response.status_code == 204:
                return True
            
            # Try parsing JSON first
            try:
                data = response.json()
            except ValueError:
                data = None

            if response.ok:
                return data
            
            # API error handling
            detail = "An unknown error occurred."
            if isinstance(data, dict) and "detail" in data:
                detail = data["detail"]
            elif isinstance(data, dict) and "errors" in data:
                detail = str(data["errors"])
            elif response.text:
                detail = response.text
                
            raise BlogAPIException(detail, status_code=response.status_code)
            
        except requests.exceptions.RequestException as e:
            raise BlogAPIException(f"Connection error: {str(e)}")

    # ── USERS ───────────────────────────────────────────────────────────────

    def list_users(self, skip: int = 0, limit: int = 100) -> List[Dict[str, Any]]:
        """List all users."""
        return self._request("GET", "/users/", params={"skip": skip, "limit": limit})

    def get_user(self, user_id: int) -> Dict[str, Any]:
        """Retrieve a specific user by ID."""
        return self._request("GET", f"/users/{user_id}")

    def create_user(self, username: str, email: str, full_name: Optional[str] = None) -> Dict[str, Any]:
        """Create a new user."""
        payload = {
            "username": username,
            "email": email,
            "full_name": full_name
        }
        return self._request("POST", "/users/", json=payload)

    def delete_user(self, user_id: int) -> bool:
        """Delete a user (cascades to their posts)."""
        return self._request("DELETE", f"/users/{user_id}")

    # ── TAGS ────────────────────────────────────────────────────────────────

    def list_tags(self) -> List[Dict[str, Any]]:
        """List all tags."""
        return self._request("GET", "/tags/")

    def create_tag(self, name: str) -> Dict[str, Any]:
        """Create a new tag."""
        payload = {"name": name}
        return self._request("POST", "/tags/", json=payload)

    def delete_tag(self, tag_id: int) -> bool:
        """Delete a tag."""
        return self._request("DELETE", f"/tags/{tag_id}")

    # ── POSTS ───────────────────────────────────────────────────────────────

    def list_posts(self, skip: int = 0, limit: int = 10, 
                   published: Optional[bool] = None, 
                   author_id: Optional[int] = None, 
                   tag: Optional[str] = None, 
                   search: Optional[str] = None) -> Dict[str, Any]:
        """List posts with optional filters."""
        params = {"skip": skip, "limit": limit}
        if published is not None:
            params["published"] = published
        if author_id is not None:
            params["author_id"] = author_id
        if tag:
            params["tag"] = tag
        if search:
            params["search"] = search
            
        return self._request("GET", "/posts/", params=params)

    def get_post(self, slug: str) -> Dict[str, Any]:
        """Get a single post by its slug (includes comments and tags)."""
        return self._request("GET", f"/posts/{slug}")

    def create_post(self, title: str, content: str, author_id: int, 
                    summary: Optional[str] = None, published: bool = False, 
                    tag_ids: List[int] = None) -> Dict[str, Any]:
        """Create a new blog post."""
        payload = {
            "title": title,
            "content": content,
            "author_id": author_id,
            "summary": summary,
            "published": published,
            "tag_ids": tag_ids or []
        }
        return self._request("POST", "/posts/", json=payload)

    def update_post(self, post_id: int, updates: Dict[str, Any]) -> Dict[str, Any]:
        """Partially update a post."""
        return self._request("PATCH", f"/posts/{post_id}", json=updates)

    def delete_post(self, post_id: int) -> bool:
        """Delete a post."""
        return self._request("DELETE", f"/posts/{post_id}")

    def toggle_publish(self, post_id: int) -> Dict[str, Any]:
        """Toggle published status of a post."""
        return self._request("PATCH", f"/posts/{post_id}/publish")

    # ── COMMENTS ────────────────────────────────────────────────────────────

    def list_comments(self, post_id: int) -> List[Dict[str, Any]]:
        """Get all comments for a post."""
        return self._request("GET", f"/posts/{post_id}/comments")

    def add_comment(self, post_id: int, body: str, author_name: str) -> Dict[str, Any]:
        """Add a comment to a published post."""
        payload = {
            "body": body,
            "author_name": author_name
        }
        return self._request("POST", f"/posts/{post_id}/comments", json=payload)

    def delete_comment(self, comment_id: int) -> bool:
        """Delete a comment by ID."""
        return self._request("DELETE", f"/comments/{comment_id}")
