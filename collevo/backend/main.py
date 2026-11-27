from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .api.deps import get_engine
from .api.auth import router as auth_router
from .api.connections import router as connections_router
from .api.posts import router as posts_router
from .api.search import router as search_router
from .api.navigation import router as navigation_router


def _seed_sample_data(engine):
    # Add initial sample students from across Chanakya University if DB is empty
    if len(engine.users) > 0:
        return

    print("--- Seeding initial students for Chanakya University ---")
    sample_users = [
        {
            "username": "aarav",
            "password": "password123",
            "name": "Aarav Sharma",
            "programme": "B.Tech Computer Science & AI",
            "year": 3,
            "bio": "AI & Deep Learning enthusiast. Working on graph neural networks.",
            "skills": "Python, PyTorch, C++, Algorithms"
        },
        {
            "username": "bhavna",
            "password": "password123",
            "name": "Bhavna Patel",
            "programme": "B.Sc Biotechnology & Life Sciences",
            "year": 3,
            "bio": "Computational biology researcher & bioinformatics hobbyist.",
            "skills": "Python, Bioinformatics, CRISPR, R"
        },
        {
            "username": "chirag",
            "password": "password123",
            "name": "Chirag Verma",
            "programme": "B.A. Arts, Humanities & Social Sciences",
            "year": 2,
            "bio": "Digital literature, ethics in AI, and creative philosophy explorer.",
            "skills": "Writing, Research, Philosophy, Public Policy"
        },
        {
            "username": "divya",
            "password": "password123",
            "name": "Divya Rao",
            "programme": "B.Tech Electronics & Computing",
            "year": 3,
            "bio": "Robotics, IoT hardware designer, and competitive programming TA.",
            "skills": "C++, DSA, Embedded C, Robotics"
        },
        {
            "username": "eshan",
            "password": "password123",
            "name": "Eshan Kulkarni",
            "programme": "BBA Management & Commerce",
            "year": 1,
            "bio": "Freshman excited about campus startups, venture building, and fintech.",
            "skills": "Product Strategy, Analytics, Public Speaking"
        }
    ]

    for u in sample_users:
        engine.signup(
            username=u["username"],
            password=u["password"],
            name=u["name"],
            programme=u["programme"],
            year=u["year"],
            bio=u["bio"],
            skills=u["skills"]
        )

    # Build the sample network:
    # Aarav -- Bhavna -- Chirag -- Eshan
    # Aarav -- Divya
    engine.send_request("aarav", "bhavna")
    engine.accept_request("aarav", "bhavna")

    engine.send_request("bhavna", "chirag")
    engine.accept_request("bhavna", "chirag")

    engine.send_request("chirag", "eshan")
    engine.accept_request("chirag", "eshan")

    engine.send_request("aarav", "divya")
    engine.accept_request("aarav", "divya")

    # Sample posts
    p1 = engine.create_post(
        "aarav",
        "Excited to present our paper on Graph Neural Networks! Looking to collaborate with students from Biotechnology and Social Sciences on interdisciplinary projects."
    )
    p2 = engine.create_post(
        "bhavna",
        "Just analyzed DNA sequence alignments in the Biotech Lab using Python. Amazing to see how computer science and algorithms directly accelerate biological discoveries!"
    )
    p3 = engine.create_post(
        "chirag",
        "Starting a university-wide discussion circle on Technology, Ethics & Digital Society. Students from all schools and branches are welcome to join!"
    )

    # Add sample likes and comments
    engine.like_post("bhavna", p1["id"])
    engine.like_post("divya", p1["id"])
    engine.add_comment("bhavna", p1["id"], "Would love to explore applying GNNs to protein interaction networks!")
    engine.add_comment("divya", p2["id"], "So cool Bhavna! Algorithms truly connect all disciplines.")


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Runs when server starts up
    engine = get_engine()
    _seed_sample_data(engine)
    yield


app = FastAPI(
    title="Collevo API",
    description="Student Networking App powered by core Data Structures & Algorithms",
    version="1.0.0",
    lifespan=lifespan
)

# Allow React frontend to access our API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Connect all our router endpoints
app.include_router(auth_router)
app.include_router(connections_router)
app.include_router(posts_router)
app.include_router(search_router)
app.include_router(navigation_router)


@app.get("/")
def root():
    # Welcome endpoint showing status and DSA summary
    engine = get_engine()
    return {
        "app": "Collevo",
        "university": "Chanakya University",
        "status": "online",
        "dsa_features": {
            "graph": "Adjacency List with BFS shortest path",
            "hash_table": "Custom separate chaining table for O(1) user lookup",
            "trie": "Prefix Tree for autocomplete search",
            "max_heap": "Chronological priority feed merge",
            "queue": "Singly linked-list FIFO queue for BFS",
            "stack": "LIFO navigation history tracking"
        },
        "stats": {
            "users_count": len(engine.users),
            "posts_count": len(engine.posts)
        }
    }
