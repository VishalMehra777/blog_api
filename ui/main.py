import sys
import os
# Ensure the root project directory is in the python path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import streamlit as st
from ui.api_client import BlogAPIClient, BlogAPIException

# Set page configuration
st.set_page_config(
    page_title="Blog API Dashboard",
    page_icon="📝",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for rich aesthetics (Dark Theme tweaks, glassmorphism, nice buttons)
st.markdown("""
<style>
    /* Styling for Blog Post Cards */
    .post-card {
        background-color: #1e293b;
        border: 1px solid #334155;
        border-radius: 10px;
        padding: 20px;
        margin-bottom: 16px;
        transition: transform 0.2s, border-color 0.2s;
    }
    .post-card:hover {
        transform: translateY(-2px);
        border-color: #3b82f6;
        background-color: #24354f;
    }
    .post-title {
        color: #ffffff;
        font-size: 20px;
        font-weight: 700;
        margin-bottom: 8px;
    }
    .post-meta {
        color: #9ca3af;
        font-size: 12px;
        margin-bottom: 12px;
    }
    .post-summary {
        color: #e5e7eb;
        font-size: 14px;
        margin-bottom: 16px;
    }
    /* Custom tag pills */
    .tag-pill {
        background-color: #0f172a;
        color: #38bdf8;
        border: 1px solid #0284c7;
        border-radius: 12px;
        padding: 2px 8px;
        font-size: 11px;
        font-weight: 600;
        margin-right: 6px;
        display: inline-block;
    }
    /* Status Badge styling */
    .status-published {
        background-color: rgba(16, 185, 129, 0.15);
        color: #10b981;
        border: 1px solid #10b981;
        border-radius: 4px;
        padding: 2px 6px;
        font-size: 10px;
        font-weight: bold;
        float: right;
    }
    .status-draft {
        background-color: rgba(245, 158, 11, 0.15);
        color: #f59e0b;
        border: 1px solid #f59e0b;
        border-radius: 4px;
        padding: 2px 6px;
        font-size: 10px;
        font-weight: bold;
        float: right;
    }
    /* Comments wrapper */
    .comment-box {
        background-color: #0f172a;
        border: 1px solid #1e293b;
        border-radius: 8px;
        padding: 12px;
        margin-bottom: 10px;
    }
    .comment-header {
        color: #3b82f6;
        font-weight: bold;
        font-size: 13px;
        margin-bottom: 4px;
    }
    .comment-body {
        color: #d1d5db;
        font-size: 13px;
    }
</style>
""", unsafe_allow_html=True)

# Initialize API Client
@st.cache_resource
def get_api_client():
    return BlogAPIClient()

client = get_api_client()

# Header banner
st.title("🚀 Blog API Dashboard")
st.markdown("Manage blog posts, registered authors, comments, and taxonomies dynamically using a Python-based Web UI.")
st.markdown("---")

# Verify connection to backend
try:
    client.list_tags()
except BlogAPIException:
    st.error("⚠️ **Unable to connect to the Blog API backend server!**\n\nPlease ensure your FastAPI server is running on `http://127.0.0.1:8000` (run `uvicorn app.main:app --reload`).")
    st.stop()

# Load main database entities
try:
    users = client.list_users()
    tags = client.list_tags()
except BlogAPIException as e:
    st.error(f"Failed to fetch data from API: {str(e)}")
    st.stop()

# Define Tabs
tab_posts, tab_users, tab_tags = st.tabs(["📝 Blog Posts", "👥 Authors & Users", "🏷️ Tag Taxonomies"])

# ── TABS 1: POSTS MANAGEMENT ──────────────────────────────────────────────────
with tab_posts:
    # Sidebar-like configuration inside columns
    filter_col, content_col = st.columns([1, 3])
    
    with filter_col:
        st.subheader("🔍 Filters & Search")
        search_query = st.text_input("Keyword Search", placeholder="Title or summary...")
        
        # User dropdown
        user_options = {u["id"]: u.get("full_name") or u["username"] for u in users}
        author_filter_val = st.selectbox("Author", options=[None] + list(user_options.keys()), 
                                         format_func=lambda x: user_options[x] if x else "All Authors")
        
        # Tag dropdown
        tag_options = [t["name"] for t in tags]
        tag_filter_val = st.selectbox("Tag", options=[None] + tag_options, 
                                      format_func=lambda x: f"#{x}" if x else "All Tags")
        
        # Published status dropdown
        status_filter_val = st.selectbox("Publish Status", options=[None, True, False],
                                         format_func=lambda x: "All Statuses" if x is None else ("Published Only" if x else "Drafts Only"))
        
        st.markdown("---")
        
        # Write Post Trigger
        st.subheader("✍️ Actions")
        if st.button("➕ Write New Post", use_container_width=True):
            st.session_state["show_create_form"] = not st.session_state.get("show_create_form", False)
            if st.session_state["show_create_form"]:
                st.session_state["selected_post_slug"] = None # Close view details if write post is clicked
                
        # Handle showing creation form
        if st.session_state.get("show_create_form", False):
            st.markdown("### Create Blog Post")
            with st.form("create_post_form", clear_on_submit=True):
                new_title = st.text_input("Title *")
                new_summary = st.text_area("Summary", placeholder="Brief description...")
                new_content = st.text_area("Content *", placeholder="Write post content here...")
                
                # Author selection
                new_author_id = st.selectbox("Author *", options=list(user_options.keys()), 
                                             format_func=lambda x: user_options[x])
                
                # Tag checkboxes
                new_tag_ids = st.multiselect("Tags", options=tags, 
                                             format_func=lambda x: x["name"])
                
                new_published = st.checkbox("Publish immediately")
                
                submitted = st.form_submit_button("Submit Post")
                if submitted:
                    if not new_title or not new_content:
                        st.error("Title and Content are required fields.")
                    else:
                        try:
                            client.create_post(
                                title=new_title,
                                content=new_content,
                                author_id=new_author_id,
                                summary=new_summary or None,
                                published=new_published,
                                tag_ids=[t["id"] for t in new_tag_ids]
                            )
                            st.success("Post created successfully!")
                            st.session_state["show_create_form"] = False
                            st.rerun()
                        except BlogAPIException as e:
                            st.error(f"Error creating post: {str(e)}")

    with content_col:
        # Load posts according to filters
        # Get pagination state
        if "post_page" not in st.session_state:
            st.session_state["post_page"] = 1
        
        limit = 5
        skip = (st.session_state["post_page"] - 1) * limit
        
        try:
            posts_response = client.list_posts(
                skip=skip,
                limit=limit,
                published=status_filter_val,
                author_id=author_filter_val,
                tag=tag_filter_val,
                search=search_query or None
            )
            posts = posts_response.get("results", [])
            total_posts = posts_response.get("total", 0)
        except BlogAPIException as e:
            st.error(f"Error fetching posts: {str(e)}")
            posts, total_posts = [], 0

        # View details controller
        selected_slug = st.session_state.get("selected_post_slug", None)
        
        if selected_slug:
            # Show Detail view instead of the list
            try:
                post_detail = client.get_post(selected_slug)
            except BlogAPIException as e:
                st.error(f"Post detail error: {str(e)}")
                st.session_state["selected_post_slug"] = None
                st.rerun()
                
            st.button("◀ Back to Posts List", on_click=lambda: st.session_state.update({"selected_post_slug": None}))
            
            # Post detail view
            st.markdown(f"# {post_detail.get('title')}")
            
            # Status Badge
            pub_status = post_detail.get("published", False)
            status_class = "status-published" if pub_status else "status-draft"
            status_text = "Published" if pub_status else "Draft"
            st.markdown(f'<span class="{status_class}">{status_text}</span>', unsafe_allow_html=True)
            
            author_detail = post_detail.get("author", {})
            author_display = author_detail.get("full_name") or author_detail.get("username") or "Unknown"
            created_date = post_detail.get("created_at", "").replace("T", " ")[:16]
            st.markdown(f"**By {author_display}** | Registered: {created_date} | Slug: `{post_detail.get('slug')}`")
            
            # Tag list
            tag_html = ""
            for t in post_detail.get("tags", []):
                tag_html += f'<span class="tag-pill">#{t["name"]}</span>'
            st.markdown(tag_html, unsafe_allow_html=True)
            st.markdown("<br>", unsafe_allow_html=True)
            
            # Post Content
            st.info(post_detail.get("summary") or "*No summary provided.*")
            st.markdown(post_detail.get("content"))
            st.markdown("---")
            
            # Actions Row
            act_col1, act_col2, act_col3 = st.columns(3)
            with act_col1:
                # Toggle publish status
                toggle_txt = "Unpublish Post" if pub_status else "Publish Post"
                if st.button(toggle_txt, use_container_width=True):
                    try:
                        client.toggle_publish(post_detail["id"])
                        st.rerun()
                    except BlogAPIException as e:
                        st.error(str(e))
                        
            with act_col2:
                # Edit Post
                if st.button("✏️ Edit Post Content", use_container_width=True):
                    st.session_state["show_edit_form"] = not st.session_state.get("show_edit_form", False)
                    
            with act_col3:
                # Delete Post
                if st.button("🗑️ Delete Post", type="primary", use_container_width=True):
                    try:
                        client.delete_post(post_detail["id"])
                        st.success("Post deleted successfully!")
                        st.session_state["selected_post_slug"] = None
                        st.rerun()
                    except BlogAPIException as e:
                        st.error(str(e))
            
            # Show edit form
            if st.session_state.get("show_edit_form", False):
                st.markdown("### Edit Post Details")
                with st.form("edit_post_form"):
                    edit_title = st.text_input("Title", value=post_detail.get("title", ""))
                    edit_summary = st.text_area("Summary", value=post_detail.get("summary" or "", ""))
                    edit_content = st.text_area("Content", value=post_detail.get("content", ""))
                    
                    # Pre-select tags
                    pre_selected_tags = [t["id"] for t in post_detail.get("tags", [])]
                    edit_tags = st.multiselect(
                        "Tags", options=tags,
                        default=[t for t in tags if t["id"] in pre_selected_tags],
                        format_func=lambda x: x["name"]
                    )
                    
                    edit_published = st.checkbox("Published", value=pub_status)
                    
                    if st.form_submit_button("Update Post"):
                        try:
                            updates = {
                                "title": edit_title,
                                "summary": edit_summary or None,
                                "content": edit_content,
                                "published": edit_published,
                                "tag_ids": [t["id"] for t in edit_tags]
                            }
                            # When title updates, backend generates a new slug
                            updated_post = client.update_post(post_detail["id"], updates)
                            st.success("Post updated!")
                            st.session_state["show_edit_form"] = False
                            # Redirect to new slug
                            st.session_state["selected_post_slug"] = updated_post.get("slug")
                            st.rerun()
                        except BlogAPIException as e:
                            st.error(str(e))
                            
            # Comments section
            st.markdown("### 💬 Comments")
            
            # Only allow commenting on published posts
            if pub_status:
                with st.form("new_comment_form", clear_on_submit=True):
                    c_name = st.text_input("Name", placeholder="Your Name")
                    c_body = st.text_area("Comment", placeholder="Add to the conversation...")
                    if st.form_submit_button("Submit Comment"):
                        if not c_name or not c_body:
                            st.error("Name and comment body are required.")
                        else:
                            try:
                                client.add_comment(post_detail["id"], c_body, c_name)
                                st.success("Comment posted!")
                                st.rerun()
                            except BlogAPIException as e:
                                st.error(str(e))
            else:
                st.warning("Comments are disabled for drafts. Publish this post to enable comments.")
            
            # Comments list
            comments = post_detail.get("comments", [])
            if not comments:
                st.info("No comments yet. Write a comment to kick off the discussion.")
            else:
                for c in comments:
                    st.markdown(f"""
                    <div class="comment-box">
                        <div class="comment-header">🧑 {c.get('author_name')} <span style="color: #6b7280; font-weight: normal; font-size: 11px;">• {c.get('created_at', '').replace('T', ' ')[:16]}</span></div>
                        <div class="comment-body">{c.get('body')}</div>
                    </div>
                    """, unsafe_allow_html=True)
                    # Delete comment button
                    if st.button("Delete Comment", key=f"del_c_{c['id']}", type="secondary"):
                        try:
                            client.delete_comment(c["id"])
                            st.success("Comment removed!")
                            st.rerun()
                        except BlogAPIException as e:
                            st.error(str(e))
                            
        else:
            # Show Posts List Grid
            st.subheader("📚 Post List")
            if not posts:
                st.info("No posts found. Refine your filters or create a new post.")
            else:
                for post in posts:
                    pub = post.get("published", False)
                    status_class = "status-published" if pub else "status-draft"
                    status_text = "Published" if pub else "Draft"
                    
                    auth = post.get("author", {})
                    auth_name = auth.get("full_name") or auth.get("username") or "Unknown"
                    date_str = post.get("created_at", "")[:10]
                    
                    tags_html = ""
                    for t in post.get("tags", []):
                        tags_html += f'<span class="tag-pill">#{t["name"]}</span>'
                        
                    st.markdown(f"""
                    <div class="post-card">
                        <span class="{status_class}">{status_text}</span>
                        <div class="post-title">{post.get('title')}</div>
                        <div class="post-meta">By {auth_name} | {date_str} | ID: {post.get('id')}</div>
                        <div class="post-summary">{post.get('summary') or 'No summary provided.'}</div>
                        {tags_html}
                    </div>
                    """, unsafe_allow_html=True)
                    
                    # Actions button overlayed in streamlit
                    btn_col1, btn_col2 = st.columns([1, 4])
                    with btn_col1:
                        # Standard callback to load detail view
                        st.button("View Details", key=f"view_{post['slug']}", 
                                  on_click=lambda slug=post['slug']: st.session_state.update({"selected_post_slug": slug}))
                    st.markdown("<br>", unsafe_allow_html=True)
                    
                # Pagination Footer
                total_pages = max(1, (total_posts + limit - 1) // limit)
                pag_col1, pag_col2, pag_col3 = st.columns([1, 2, 1])
                
                with pag_col1:
                    if st.button("◀ Previous", disabled=st.session_state["post_page"] <= 1):
                        st.session_state["post_page"] -= 1
                        st.rerun()
                with pag_col2:
                    st.markdown(f"<div style='text-align: center; color: #9ca3af; font-weight: bold;'>Page {st.session_state['post_page']} of {total_pages} ({total_posts} posts total)</div>", unsafe_allow_html=True)
                with pag_col3:
                    if st.button("Next ▶", disabled=st.session_state["post_page"] >= total_pages):
                        st.session_state["post_page"] += 1
                        st.rerun()

# ── TABS 2: USERS/AUTHORS MANAGEMENT ──────────────────────────────────────────
with tab_users:
    u_col1, u_col2 = st.columns([3, 2])
    
    with u_col1:
        st.subheader("👤 Registered Authors")
        
        # Display Table of users
        user_list_data = []
        for u in users:
            user_list_data.append({
                "ID": u["id"],
                "Username": u["username"],
                "Email": u["email"],
                "Full Name": u.get("full_name") or "None",
                "Created Date": u.get("created_at", "").replace("T", " ")[:16]
            })
        
        if user_list_data:
            st.table(user_list_data)
            
            st.markdown("### Delete Author")
            del_user_id = st.selectbox("Select User to Remove", options=[u["id"] for u in users],
                                       format_func=lambda x: next(u["username"] for u in users if u["id"] == x))
            
            if st.button("🗑️ Delete Selected User", type="primary"):
                # Confirm message
                username_to_delete = next(u["username"] for u in users if u["id"] == del_user_id)
                try:
                    client.delete_user(del_user_id)
                    st.success(f"User '{username_to_delete}' removed successfully!")
                    st.rerun()
                except BlogAPIException as e:
                    st.error(str(e))
        else:
            st.info("No registered users.")
            
    with u_col2:
        st.subheader("➕ Register New User")
        with st.form("add_user_form", clear_on_submit=True):
            reg_username = st.text_input("Username *", placeholder="e.g. alice")
            reg_email = st.text_input("Email *", placeholder="e.g. alice@example.com")
            reg_fullname = st.text_input("Full Name", placeholder="e.g. Alice Johnson")
            
            if st.form_submit_button("Register"):
                if not reg_username or not reg_email:
                    st.error("Username and Email are required.")
                else:
                    try:
                        client.create_user(reg_username, reg_email, reg_fullname or None)
                        st.success(f"Author '{reg_username}' registered successfully!")
                        st.rerun()
                    except BlogAPIException as e:
                        st.error(str(e))

# ── TABS 3: TAG TAXONOMIES MANAGEMENT ──────────────────────────────────────────
with tab_tags:
    t_col1, t_col2 = st.columns([3, 2])
    
    with t_col1:
        st.subheader("🏷️ Available Tags")
        
        tag_list_data = []
        for t in tags:
            tag_list_data.append({
                "ID": t["id"],
                "Tag Name": t["name"]
            })
            
        if tag_list_data:
            st.table(tag_list_data)
            
            st.markdown("### Delete Tag")
            del_tag_id = st.selectbox("Select Tag to Remove", options=[t["id"] for t in tags],
                                      format_func=lambda x: next(t["name"] for t in tags if t["id"] == x))
            
            if st.button("🗑️ Delete Selected Tag", type="primary"):
                tag_name_to_delete = next(t["name"] for t in tags if t["id"] == del_tag_id)
                try:
                    client.delete_tag(del_tag_id)
                    st.success(f"Tag '{tag_name_to_delete}' deleted successfully!")
                    st.rerun()
                except BlogAPIException as e:
                    st.error(str(e))
        else:
            st.info("No tags found.")
            
    with t_col2:
        st.subheader("➕ Create New Tag")
        with st.form("add_tag_form", clear_on_submit=True):
            reg_tag_name = st.text_input("Tag Name *", placeholder="e.g. tutorial").strip().lower()
            
            if st.form_submit_button("Create Tag"):
                if not reg_tag_name:
                    st.error("Tag name is required.")
                else:
                    try:
                        client.create_tag(reg_tag_name)
                        st.success(f"Tag '#{reg_tag_name}' created!")
                        st.rerun()
                    except BlogAPIException as e:
                        st.error(str(e))
