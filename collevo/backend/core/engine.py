import hashlib
import uuid
from datetime import datetime

from .graph import Graph
from .hash_table import HashTable
from .trie import Trie
from .heap import MaxHeap
from .stack import Stack
from ..db.database import Database


class CollevoEngine:

    def __init__(self, db=None):
        # 1. Custom Hash Table for storing users with O(1) lookup
        self.users = HashTable(capacity=512)

        # 2. Graph for friend network & BFS paths
        self.graph = Graph()

        # 3. Two Tries: one for searching by name, one by username
        self.name_trie = Trie()
        self.username_trie = Trie()

        # 4. In-memory storage for posts
        self.posts = {}          # post_id -> post dictionary
        self.user_posts = {}     # username -> list of their post_ids

        # 5. Stacks for tracking navigation history for each user
        self.nav_stacks = {}     # username -> Stack object

        # 6. SQLite database helper to save everything to disk
        if db is not None:
            self.db = db
        else:
            self.db = Database()

        # Load any existing data from database into our data structures
        self._load_from_db()

    def _load_from_db(self):
        # When app starts up, read data from SQLite and put into our data structures

        # load all users into Hash Table, Graph, and Tries
        raw_users = self.db.load_users()
        for u in raw_users:
            username = u["username"]
            self.users.put(username, u)
            self.graph.add_user(username)
            if u.get("name"):
                self.name_trie.insert(u["name"], username)
            self.username_trie.insert(username, username)
            self.user_posts[username] = []
            self.nav_stacks[username] = Stack()

        # load accepted connections into Graph
        connections = self.db.load_connections()
        for u1, u2 in connections:
            self.graph.add_connection(u1, u2)

        # load pending requests into Graph
        requests = self.db.load_connection_requests()
        for from_u, to_u in requests:
            self.graph.send_request(from_u, to_u)

        # load posts
        raw_posts = self.db.load_posts()
        for p in raw_posts:
            pid = p["id"]
            author = p["username"]
            self.posts[pid] = {
                "id": pid,
                "username": author,
                "content": p["content"],
                "created_at": p["created_at"],
                "likes": set(),
                "comments": []
            }
            if author in self.user_posts:
                self.user_posts[author].insert(0, pid)  # newest first
            else:
                self.user_posts[author] = [pid]

        # load likes
        raw_likes = self.db.load_likes()
        for pid, u in raw_likes:
            if pid in self.posts:
                self.posts[pid]["likes"].add(u)

        # load comments
        raw_comments = self.db.load_comments()
        for c in raw_comments:
            pid = c["post_id"]
            if pid in self.posts:
                self.posts[pid]["comments"].append(c)

    # ---------------------------------------------------------
    # Authentication & Profile Management
    # ---------------------------------------------------------

    def _hash_password(self, password):
        # Simple SHA-256 hash so we don't store plain text passwords
        return hashlib.sha256(password.encode("utf-8")).hexdigest()

    def _safe_user(self, user_record):
        # Copy user info without revealing the password hash to the frontend
        if not user_record:
            return None
        safe = dict(user_record)
        safe.pop("password_hash", None)
        return safe

    def signup(self, username, password, name, programme="", year=1, bio="", skills=""):
        # Register a new student account
        username = username.strip().lower()
        if not username or not password or not name:
            raise ValueError("Username, password, and name are required.")

        # Check if username is already taken using our Hash Table in O(1)
        if self.users.contains(username):
            raise ValueError("Username '" + username + "' is already taken.")

        now = datetime.utcnow().isoformat()
        user_record = {
            "username": username,
            "password_hash": self._hash_password(password),
            "name": name.strip(),
            "programme": programme.strip(),
            "year": int(year) if year else 1,
            "bio": bio.strip(),
            "skills": skills.strip(),
            "created_at": now
        }

        # 1. Store in our custom Hash Table
        self.users.put(username, user_record)

        # 2. Add as a node in our Graph
        self.graph.add_user(username)

        # 3. Add to Tries for fast search
        self.name_trie.insert(user_record["name"], username)
        self.username_trie.insert(username, username)

        # 4. Initialize empty post list and navigation stack
        self.user_posts[username] = []
        self.nav_stacks[username] = Stack()

        # 5. Save to SQLite database so it stays permanently
        self.db.save_user(user_record)

        return self._safe_user(user_record)

    def login(self, username, password):
        # Check login credentials
        username = username.strip().lower()
        user_record = self.users.get(username)
        if not user_record:
            return None

        # Compare hashed passwords
        if user_record["password_hash"] == self._hash_password(password):
            return self._safe_user(user_record)
        return None

    def get_profile(self, username):
        # Fetch user profile from Hash Table
        username = username.strip().lower()
        user_record = self.users.get(username)
        return self._safe_user(user_record)

    def update_profile(self, username, name=None, programme=None, year=None, bio=None, skills=None):
        # Update user details in memory and in SQLite
        username = username.strip().lower()
        user_record = self.users.get(username)
        if not user_record:
            raise ValueError("User not found.")

        updates = {}
        if name is not None and name.strip():
            old_name = user_record["name"]
            new_name = name.strip()
            # Update Trie: remove old name, insert new name
            self.name_trie.remove(old_name, username)
            self.name_trie.insert(new_name, username)
            user_record["name"] = new_name
            updates["name"] = new_name

        if programme is not None:
            user_record["programme"] = programme.strip()
            updates["programme"] = user_record["programme"]

        if year is not None:
            user_record["year"] = int(year)
            updates["year"] = user_record["year"]

        if bio is not None:
            user_record["bio"] = bio.strip()
            updates["bio"] = user_record["bio"]

        if skills is not None:
            user_record["skills"] = skills.strip()
            updates["skills"] = user_record["skills"]

        # Save changes back to Hash Table and SQLite
        self.users.put(username, user_record)
        self.db.update_user(username, updates)
        return self._safe_user(user_record)

    # ---------------------------------------------------------
    # Graph & Connections (Graph, BFS, Queue)
    # ---------------------------------------------------------

    def send_request(self, from_user, to_user):
        # Send a connection request (adds a directed edge)
        from_user = from_user.strip().lower()
        to_user = to_user.strip().lower()

        if from_user == to_user:
            raise ValueError("You cannot send a connection request to yourself.")
        if not self.users.contains(to_user):
            raise ValueError("Recipient user does not exist.")

        # Check if already connected
        if to_user in self.graph.get_connections(from_user):
            raise ValueError("You are already connected to this user.")

        # Check if already sent
        if to_user in self.graph.get_sent_requests(from_user):
            raise ValueError("Connection request already sent.")

        # If they already sent us a request, automatically accept it!
        if from_user in self.graph.get_sent_requests(to_user):
            return self.accept_request(from_user=to_user, to_user=from_user)

        self.graph.send_request(from_user, to_user)
        self.db.save_connection_request(from_user, to_user)
        return {"status": "sent", "from_user": from_user, "to_user": to_user}

    def accept_request(self, from_user, to_user):
        # Accept a connection request (turns into an undirected edge)
        from_user = from_user.strip().lower()
        to_user = to_user.strip().lower()

        if from_user not in self.graph.get_pending_requests(to_user):
            raise ValueError("No pending request found from this user.")

        self.graph.accept_request(from_user, to_user)
        self.db.remove_connection_request(from_user, to_user)
        self.db.save_connection(from_user, to_user)
        return {"status": "accepted", "user1": from_user, "user2": to_user}

    def reject_request(self, from_user, to_user):
        # Reject incoming connection request
        from_user = from_user.strip().lower()
        to_user = to_user.strip().lower()

        self.graph.reject_request(from_user, to_user)
        self.db.remove_connection_request(from_user, to_user)
        return {"status": "rejected", "from_user": from_user, "to_user": to_user}

    def cancel_request(self, from_user, to_user):
        # Cancel outgoing request
        from_user = from_user.strip().lower()
        to_user = to_user.strip().lower()

        self.graph.cancel_request(from_user, to_user)
        self.db.remove_connection_request(from_user, to_user)
        return {"status": "cancelled", "from_user": from_user, "to_user": to_user}

    def remove_connection(self, user1, user2):
        # Remove an accepted connection
        user1 = user1.strip().lower()
        user2 = user2.strip().lower()

        self.graph.remove_connection(user1, user2)
        self.db.remove_connection(user1, user2)
        return {"status": "removed", "user1": user1, "user2": user2}

    def get_connections(self, username):
        # Return list of user profiles connected to this user
        username = username.strip().lower()
        conn_names = self.graph.get_connections(username)
        result = []
        for u in conn_names:
            if self.users.contains(u):
                result.append(self.get_profile(u))
        return result

    def get_pending_requests(self, username):
        # Return list of profiles that sent requests to this user
        username = username.strip().lower()
        senders = self.graph.get_pending_requests(username)
        result = []
        for u in senders:
            if self.users.contains(u):
                result.append(self.get_profile(u))
        return result

    def get_sent_requests(self, username):
        # Return list of profiles this user sent requests to
        username = username.strip().lower()
        recipients = self.graph.get_sent_requests(username)
        result = []
        for u in recipients:
            if self.users.contains(u):
                result.append(self.get_profile(u))
        return result

    def get_mutual_connections(self, user1, user2):
        # Return list of mutual friends
        user1 = user1.strip().lower()
        user2 = user2.strip().lower()
        mutual_names = self.graph.get_mutual_connections(user1, user2)
        result = []
        for u in mutual_names:
            if self.users.contains(u):
                result.append(self.get_profile(u))
        return result

    def get_connection_degree(self, user1, user2):
        # Uses BFS to find the shortest path between two students
        user1 = user1.strip().lower()
        user2 = user2.strip().lower()
        degree, path = self.graph.bfs_shortest_path(user1, user2)

        # Make a friendly label like 1st, 2nd, 3rd degree
        if degree == 1:
            label = "1st"
        elif degree == 2:
            label = "2nd"
        elif degree == 3:
            label = "3rd"
        elif degree is not None:
            label = str(degree) + "th"
        else:
            label = "Not connected"

        return {
            "user1": user1,
            "user2": user2,
            "degree": degree,
            "path": path,
            "label": label
        }

    def suggest_people(self, username, limit=10):
        # Suggest friends of friends
        username = username.strip().lower()
        suggestions = self.graph.suggest_people(username, limit=limit)
        results = []
        for cand_username, count in suggestions:
            prof = self.get_profile(cand_username)
            if prof:
                results.append({
                    "user": prof,
                    "mutual_count": count
                })
        return results

    def get_relationship_status(self, current_user, target_user):
        # Find connection status between two students
        if current_user == target_user:
            return "self"
        if target_user in self.graph.get_connections(current_user):
            return "connected"
        if target_user in self.graph.get_pending_requests(current_user):
            return "pending_incoming"
        if target_user in self.graph.get_sent_requests(current_user):
            return "pending_outgoing"
        return "none"

    # ---------------------------------------------------------
    # Posts, Feed (MaxHeap), Likes, and Comments
    # ---------------------------------------------------------

    def create_post(self, username, content):
        # Create a new post
        username = username.strip().lower()
        if not content or not content.strip():
            raise ValueError("Post content cannot be empty.")
        if not self.users.contains(username):
            raise ValueError("User not found.")

        post_id = str(uuid.uuid4())
        now = datetime.utcnow().isoformat()
        post_record = {
            "id": post_id,
            "username": username,
            "content": content.strip(),
            "created_at": now
        }

        # Store in memory
        self.posts[post_id] = {
            "id": post_id,
            "username": username,
            "content": content.strip(),
            "created_at": now,
            "likes": set(),
            "comments": []
        }
        if username not in self.user_posts:
            self.user_posts[username] = []
        self.user_posts[username].insert(0, post_id)

        # Save to SQLite
        self.db.save_post(post_record)

        return self._format_post(post_id, current_user=username)

    def delete_post(self, username, post_id):
        # Delete user's own post
        username = username.strip().lower()
        post = self.posts.get(post_id)
        if not post:
            raise ValueError("Post not found.")
        if post["username"] != username:
            raise ValueError("You are not authorized to delete this post.")

        del self.posts[post_id]
        if username in self.user_posts and post_id in self.user_posts[username]:
            self.user_posts[username].remove(post_id)

        self.db.delete_post(post_id)
        return {"status": "deleted", "post_id": post_id}

    def _format_post(self, post_id, current_user=None):
        # Helper to format a post dictionary nicely for API response
        post = self.posts.get(post_id)
        if not post:
            return None
        author_profile = self.get_profile(post["username"])
        likes_set = post.get("likes", set())
        comments_list = post.get("comments", [])

        is_liked = False
        if current_user and current_user in likes_set:
            is_liked = True

        return {
            "id": post["id"],
            "username": post["username"],
            "author": author_profile,
            "content": post["content"],
            "created_at": post["created_at"],
            "likes_count": len(likes_set),
            "is_liked": is_liked,
            "comments_count": len(comments_list),
            "comments": comments_list
        }

    def get_user_posts(self, username, current_user=None):
        # Get all posts by a specific user (newest first)
        username = username.strip().lower()
        pids = self.user_posts.get(username, [])
        posts_list = []
        for pid in pids:
            if pid in self.posts:
                formatted = self._format_post(pid, current_user=current_user)
                if formatted:
                    posts_list.append(formatted)
        return posts_list

    def get_feed(self, username, limit=50):
        # Build home feed using our custom MaxHeap!
        # Step 1: gather all posts from user and their friends
        username = username.strip().lower()
        connections = self.graph.get_connections(username)
        feed_sources = set(connections)
        feed_sources.add(username)

        candidate_posts = []
        for author in feed_sources:
            for pid in self.user_posts.get(author, []):
                p = self.posts.get(pid)
                if p:
                    candidate_posts.append(p)

        # Step 2: build a Max-Heap from the candidate posts in O(n)
        max_heap = MaxHeap()
        max_heap.build_heap(candidate_posts)

        # Step 3: extract max (newest post) one by one in O(log n)
        result = []
        while not max_heap.is_empty() and len(result) < limit:
            top_post = max_heap.extract_max()
            formatted = self._format_post(top_post["id"], current_user=username)
            if formatted:
                result.append(formatted)

        return result

    def like_post(self, username, post_id):
        # Like a post
        username = username.strip().lower()
        post = self.posts.get(post_id)
        if not post:
            raise ValueError("Post not found.")

        post["likes"].add(username)
        self.db.save_like(post_id, username)
        return {"status": "liked", "post_id": post_id, "likes_count": len(post["likes"])}

    def unlike_post(self, username, post_id):
        # Unlike a post
        username = username.strip().lower()
        post = self.posts.get(post_id)
        if not post:
            raise ValueError("Post not found.")

        post["likes"].discard(username)
        self.db.remove_like(post_id, username)
        return {"status": "unliked", "post_id": post_id, "likes_count": len(post["likes"])}

    def add_comment(self, username, post_id, content, parent_id=None):
        # Add a comment or reply
        username = username.strip().lower()
        if not content or not content.strip():
            raise ValueError("Comment cannot be empty.")
        post = self.posts.get(post_id)
        if not post:
            raise ValueError("Post not found.")

        comment_id = str(uuid.uuid4())
        now = datetime.utcnow().isoformat()
        author_prof = self.get_profile(username)
        author_name = author_prof["name"] if author_prof else username

        comment_record = {
            "id": comment_id,
            "post_id": post_id,
            "username": username,
            "author_name": author_name,
            "content": content.strip(),
            "parent_id": parent_id,
            "created_at": now
        }

        post["comments"].append(comment_record)
        self.db.save_comment(comment_record)
        return comment_record

    def get_comments(self, post_id):
        # Get all comments for a post
        post = self.posts.get(post_id)
        if not post:
            return []
        return post.get("comments", [])

    # ---------------------------------------------------------
    # Search via Prefix Trie
    # ---------------------------------------------------------

    def search_users(self, prefix, limit=10):
        # Search students using our custom Trie (Prefix Tree)
        # Type "a" -> instantly gives all students starting with "a"
        if not prefix or not prefix.strip():
            return []

        prefix = prefix.strip()
        name_matches = self.name_trie.search_prefix(prefix, limit=limit)
        uname_matches = self.username_trie.search_prefix(prefix, limit=limit)

        matched_usernames = []
        seen = set()
        for u in name_matches + uname_matches:
            if u not in seen:
                seen.add(u)
                matched_usernames.append(u)
            if len(matched_usernames) >= limit:
                break

        results = []
        for u in matched_usernames:
            if self.users.contains(u):
                results.append(self.get_profile(u))
        return results

    # ---------------------------------------------------------
    # Navigation History via Stack (LIFO)
    # ---------------------------------------------------------

    def push_navigation(self, username, page):
        # Push page onto user's navigation stack
        username = username.strip().lower()
        if username not in self.nav_stacks:
            self.nav_stacks[username] = Stack()
        self.nav_stacks[username].push(page)
        return {"status": "pushed", "page": page, "depth": len(self.nav_stacks[username])}

    def pop_navigation(self, username):
        # Pop previous page when user goes back
        username = username.strip().lower()
        if username not in self.nav_stacks or self.nav_stacks[username].is_empty():
            return {"page": None, "depth": 0}
        prev_page = self.nav_stacks[username].pop()
        return {"page": prev_page, "depth": len(self.nav_stacks[username])}

    def get_navigation_stack(self, username):
        # Inspect current stack items
        username = username.strip().lower()
        stack = self.nav_stacks.get(username)
        if stack:
            return list(stack.items)
        return []
