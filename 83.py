
import streamlit as st
import sqlite3
from pathlib import Path
from datetime import datetime
from uuid import uuid4

# Application settings
st.set_page_config(
    page_title="MiniGram",
    page_icon="📸",
    layout="centered"
)

UPLOAD_DIR = Path("uploads")
UPLOAD_DIR.mkdir(exist_ok=True)

# Database connection
conn = sqlite3.connect("instagram.db", check_same_thread=False)

conn.execute("""
CREATE TABLE IF NOT EXISTS posts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL,
    caption TEXT,
    image_path TEXT NOT NULL,
    likes INTEGER DEFAULT 0,
    created_at TEXT NOT NULL
)
""")
conn.commit()

# Application title
st.title("📸 MiniGram")
st.caption("A simple Instagram-like app built using Python")

# Navigation
page = st.sidebar.radio(
    "Navigation",
    ["Home", "Upload Post", "Profile"]
)

username = st.sidebar.text_input(
    "Your username",
    value="demo_user"
).strip()

if page == "Upload Post":
    st.header("Create a New Post")

    uploaded_file = st.file_uploader(
        "Choose an image",
        type=["jpg", "jpeg", "png"]
    )

    caption = st.text_area("Write a caption")

    if uploaded_file:
        st.image(uploaded_file, width=350)

        if st.button("Publish Post"):
            if not username:
                st.error("Enter a username first.")
            else:
                suffix = Path(uploaded_file.name).suffix.lower()
                filename = f"{uuid4().hex}{suffix}"
                filepath = UPLOAD_DIR / filename

                filepath.write_bytes(uploaded_file.getvalue())

                conn.execute(
                    """INSERT INTO posts
                    (username, caption, image_path, created_at)
                    VALUES (?, ?, ?, ?)""",
                    (
                        username,
                        caption,
                        str(filepath),
                        datetime.now().isoformat()
                    )
                )
                conn.commit()
                st.success("Post published successfully!")

elif page == "Home":
    st.header("Home Feed")

    posts = conn.execute(
        """SELECT id, username, caption, image_path, likes
        FROM posts ORDER BY id DESC"""
    ).fetchall()

    if not posts:
        st.info("No posts yet. Upload your first photo!")

    for post in posts:
        post_id, author, caption, image_path, likes = post

        st.subheader(f"@{author}")

        if Path(image_path).exists():
            st.image(image_path, use_container_width=True)

        st.write(caption)
        st.write(f"❤️ {likes} likes")

        if st.button("❤️ Like", key=f"like_{post_id}"):
            conn.execute(
                "UPDATE posts SET likes = likes + 1 WHERE id = ?",
                (post_id,)
            )
            conn.commit()
            st.rerun()

        st.divider()

elif page == "Profile":
    st.header(f"👤 @{username}")

    count = conn.execute(
        "SELECT COUNT(*) FROM posts WHERE username = ?",
        (username,)
    ).fetchone()[0]

    st.metric("Total Posts", count)

    images = conn.execute(
        "SELECT image_path FROM posts WHERE username = ?",
        (username,)
    ).fetchall()

    for (image_path,) in images:
        if Path(image_path).exists():
            st.image(image_path, width=250)

conn.close()
