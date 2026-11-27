import sqlite3
import os
from datetime import datetime


class Database:

    def __init__(self, db_path=None):
        if db_path is None:
            # Default to collevo.db in the backend folder
            base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            db_path = os.path.join(base_dir, "collevo.db")
        self.db_path = db_path
        self._init_db()

    def get_connection(self):
        # Open a connection to our SQLite database file
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row  # lets us access columns by name
        conn.execute("PRAGMA foreign_keys = ON")
        return conn

    def _init_db(self):
        # Create our 6 tables if they don't already exist
        with self.get_connection() as conn:
            cursor = conn.cursor()

            # 1. Users table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    username TEXT PRIMARY KEY,
                    password_hash TEXT NOT NULL,
                    name TEXT NOT NULL,
                    programme TEXT DEFAULT '',
                    year INTEGER DEFAULT 1,
                    bio TEXT DEFAULT '',
                    skills TEXT DEFAULT '',
                    created_at TEXT NOT NULL
                )
            """)

            # 2. Accepted Connections (undirected graph edges)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS connections (
                    user1 TEXT NOT NULL,
                    user2 TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    PRIMARY KEY (user1, user2),
                    FOREIGN KEY (user1) REFERENCES users(username) ON DELETE CASCADE,
                    FOREIGN KEY (user2) REFERENCES users(username) ON DELETE CASCADE
                )
            """)

            # 3. Pending Requests (directed graph edges)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS connection_requests (
                    from_user TEXT NOT NULL,
                    to_user TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    PRIMARY KEY (from_user, to_user),
                    FOREIGN KEY (from_user) REFERENCES users(username) ON DELETE CASCADE,
                    FOREIGN KEY (to_user) REFERENCES users(username) ON DELETE CASCADE
                )
            """)

            # 4. Posts table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS posts (
                    id TEXT PRIMARY KEY,
                    username TEXT NOT NULL,
                    content TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    FOREIGN KEY (username) REFERENCES users(username) ON DELETE CASCADE
                )
            """)

            # 5. Likes table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS likes (
                    post_id TEXT NOT NULL,
                    username TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    PRIMARY KEY (post_id, username),
                    FOREIGN KEY (post_id) REFERENCES posts(id) ON DELETE CASCADE,
                    FOREIGN KEY (username) REFERENCES users(username) ON DELETE CASCADE
                )
            """)

            # 6. Comments table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS comments (
                    id TEXT PRIMARY KEY,
                    post_id TEXT NOT NULL,
                    username TEXT NOT NULL,
                    content TEXT NOT NULL,
                    parent_id TEXT DEFAULT NULL,
                    created_at TEXT NOT NULL,
                    FOREIGN KEY (post_id) REFERENCES posts(id) ON DELETE CASCADE,
                    FOREIGN KEY (username) REFERENCES users(username) ON DELETE CASCADE
                )
            """)
            conn.commit()

    # ---------------------------------------------------------
    # Batch Load Methods (Used at App Startup)
    # ---------------------------------------------------------

    def load_users(self):
        # Fetch all user records from SQLite
        with self.get_connection() as conn:
            rows = conn.execute("SELECT * FROM users").fetchall()
            return [dict(row) for row in rows]

    def load_connections(self):
        # Fetch all accepted connections (user1, user2)
        with self.get_connection() as conn:
            rows = conn.execute("SELECT user1, user2 FROM connections").fetchall()
            return [(row["user1"], row["user2"]) for row in rows]

    def load_connection_requests(self):
        # Fetch all pending requests (from_user, to_user)
        with self.get_connection() as conn:
            rows = conn.execute("SELECT from_user, to_user FROM connection_requests").fetchall()
            return [(row["from_user"], row["to_user"]) for row in rows]

    def load_posts(self):
        # Fetch all posts from SQLite
        with self.get_connection() as conn:
            rows = conn.execute("SELECT * FROM posts ORDER BY created_at ASC").fetchall()
            return [dict(row) for row in rows]

    def load_likes(self):
        # Fetch all likes (post_id, username)
        with self.get_connection() as conn:
            rows = conn.execute("SELECT post_id, username FROM likes").fetchall()
            return [(row["post_id"], row["username"]) for row in rows]

    def load_comments(self):
        # Fetch all comments
        with self.get_connection() as conn:
            rows = conn.execute("SELECT * FROM comments ORDER BY created_at ASC").fetchall()
            return [dict(row) for row in rows]

    # ---------------------------------------------------------
    # Save & Mutation Methods (Called when data changes)
    # ---------------------------------------------------------

    def save_user(self, user_dict):
        # Insert a new user into SQLite
        with self.get_connection() as conn:
            conn.execute("""
                INSERT OR REPLACE INTO users (username, password_hash, name, programme, year, bio, skills, created_at)
                VALUES (:username, :password_hash, :name, :programme, :year, :bio, :skills, :created_at)
            """, user_dict)
            conn.commit()

    def update_user(self, username, fields_dict):
        # Update user profile details
        if not fields_dict:
            return
        set_clauses = [k + " = :" + k for k in fields_dict.keys()]
        sql = "UPDATE users SET " + ", ".join(set_clauses) + " WHERE username = :_target_username"
        params = dict(fields_dict)
        params["_target_username"] = username
        with self.get_connection() as conn:
            conn.execute(sql, params)
            conn.commit()

    def save_connection(self, user1, user2):
        # Save accepted connection (stored in alphabetical order so no duplicates)
        u1, u2 = sorted([user1, user2])
        now = datetime.utcnow().isoformat()
        with self.get_connection() as conn:
            conn.execute("""
                INSERT OR IGNORE INTO connections (user1, user2, created_at)
                VALUES (?, ?, ?)
            """, (u1, u2, now))
            conn.commit()

    def remove_connection(self, user1, user2):
        # Remove an accepted connection
        u1, u2 = sorted([user1, user2])
        with self.get_connection() as conn:
            conn.execute("DELETE FROM connections WHERE user1 = ? AND user2 = ?", (u1, u2))
            conn.commit()

    def save_connection_request(self, from_user, to_user):
        # Save a directed request
        now = datetime.utcnow().isoformat()
        with self.get_connection() as conn:
            conn.execute("""
                INSERT OR IGNORE INTO connection_requests (from_user, to_user, created_at)
                VALUES (?, ?, ?)
            """, (from_user, to_user, now))
            conn.commit()

    def remove_connection_request(self, from_user, to_user):
        # Delete a connection request
        with self.get_connection() as conn:
            conn.execute("DELETE FROM connection_requests WHERE from_user = ? AND to_user = ?", (from_user, to_user))
            conn.commit()

    def save_post(self, post_dict):
        # Save a new post
        with self.get_connection() as conn:
            conn.execute("""
                INSERT INTO posts (id, username, content, created_at)
                VALUES (:id, :username, :content, :created_at)
            """, post_dict)
            conn.commit()

    def delete_post(self, post_id):
        # Delete a post and its likes & comments
        with self.get_connection() as conn:
            conn.execute("DELETE FROM posts WHERE id = ?", (post_id,))
            conn.execute("DELETE FROM likes WHERE post_id = ?", (post_id,))
            conn.execute("DELETE FROM comments WHERE post_id = ?", (post_id,))
            conn.commit()

    def save_like(self, post_id, username):
        # Save a like
        now = datetime.utcnow().isoformat()
        with self.get_connection() as conn:
            conn.execute("""
                INSERT OR IGNORE INTO likes (post_id, username, created_at)
                VALUES (?, ?, ?)
            """, (post_id, username, now))
            conn.commit()

    def remove_like(self, post_id, username):
        # Remove a like
        with self.get_connection() as conn:
            conn.execute("DELETE FROM likes WHERE post_id = ? AND username = ?", (post_id, username))
            conn.commit()

    def save_comment(self, comment_dict):
        # Save a comment
        with self.get_connection() as conn:
            conn.execute("""
                INSERT INTO comments (id, post_id, username, content, parent_id, created_at)
                VALUES (:id, :post_id, :username, :content, :parent_id, :created_at)
            """, comment_dict)
            conn.commit()
