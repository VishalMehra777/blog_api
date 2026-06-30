# Blog API Streamlit Web Application

This directory contains the Python Web UI client for the Blog Posts API, built using **Streamlit** and **requests**. It runs as a reactive web application in your browser.

---

## 📂 Web UI Project Structure

```text
ui/
├── api_client.py      # Abstracted API client wrapper using `requests`
├── main.py            # Streamlit main application logic and layouts
└── README.md          # Guide and execution instructions (this file)
```

---

## 🔧 Architectural Concept

The application follows a clean layout:

1. **API Client (`api_client.py`)**: 
   Abstracts all the network calls (`GET`, `POST`, `PATCH`, `DELETE`) to the FastAPI backend. If the API returns errors (e.g. 400 Bad Request), the client raises a custom `BlogAPIException` that the UI displays using Streamlit alerts.
   
2. **Streamlit UI (`main.py`)**:
   Constructs a reactive web page containing:
   * **Blog Posts Tab**: List posts, filter results dynamically (by search term, author, tag name, and draft status), navigate pages (pagination), view detailed contents, delete posts, and read/post comments.
   * **Authors & Users Tab**: Add new authors or delete selected users.
   * **Tag Taxonomies Tab**: Create new tag labels or delete existing tag labels.

---

## 🚀 Running the Web App

### 1. Run the FastAPI Backend
Ensure the FastAPI server is running on `http://127.0.0.1:8000`:

```bash
# From the project root folder
.venv\Scripts\uvicorn.exe app.main:app --reload
```

### 2. Launch the Streamlit Frontend
In a new terminal window, start the Streamlit web server:

```bash
# From the project root folder
.venv\Scripts\streamlit.exe run ui/main.py
```

This will automatically open your web browser to `http://localhost:8501`, showing the Blog API Dashboard!
