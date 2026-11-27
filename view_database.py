import sqlite3
import os

db_path = os.path.join(os.path.dirname(__file__), "collevo", "backend", "collevo.db")

if not os.path.exists(db_path):
    print("Database file not found at:", db_path)
    exit(1)

conn = sqlite3.connect(db_path)
conn.row_factory = sqlite3.Row
cursor = conn.cursor()

print("=" * 60)
print("             COLLEVO DATABASE VIEWER")
print("=" * 60)

# 1. Users Table
print("\n[1] USERS TABLE (`users`):")
print("-" * 60)
users = cursor.execute("SELECT username, name, programme, year, created_at FROM users").fetchall()
for u in users:
    print(f"  @{u['username']:<20} | {u['name']:<18} | {u['programme']} (Year {u['year']})")

# 2. Connections Table
print("\n[2] CONNECTIONS TABLE (`connections`):")
print("-" * 60)
conns = cursor.execute("SELECT user1, user2 FROM connections").fetchall()
if conns:
    for c in conns:
        print(f"  @{c['user1']} <----> @{c['user2']}")
else:
    print("  (No connections yet)")

# 3. Connection Requests
print("\n[3] PENDING REQUESTS (`connection_requests`):")
print("-" * 60)
reqs = cursor.execute("SELECT from_user, to_user FROM connection_requests").fetchall()
if reqs:
    for r in reqs:
        print(f"  @{r['from_user']}  --->  @{r['to_user']}")
else:
    print("  (No pending requests)")

# 4. Posts Table
print("\n[4] POSTS TABLE (`posts`):")
print("-" * 60)
posts = cursor.execute("SELECT id, username, content, created_at FROM posts").fetchall()
if posts:
    for p in posts:
        preview = p['content'][:60] + "..." if len(p['content']) > 60 else p['content']
        print(f"  [@{p['username']}] \"{preview}\"")
else:
    print("  (No posts yet)")

# 5. Likes & Comments Summary
likes_count = cursor.execute("SELECT COUNT(*) FROM likes").fetchone()[0]
comments_count = cursor.execute("SELECT COUNT(*) FROM comments").fetchone()[0]
print("\n[5] STATS:")
print("-" * 60)
print(f"  Total Likes: {likes_count} | Total Comments: {comments_count}")
print("=" * 60)

conn.close()
