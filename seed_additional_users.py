import os
import sys
import hashlib
from datetime import datetime, timedelta

# Add backend directory to path
base_dir = os.path.dirname(os.path.abspath(__file__))
backend_dir = os.path.join(base_dir, "collevo", "backend")
sys.path.insert(0, base_dir)

from collevo.backend.core.engine import CollevoEngine
from collevo.backend.db.database import Database

def hash_pw(pw):
    return hashlib.sha256(pw.encode("utf-8")).hexdigest()

db = Database(os.path.join(backend_dir, "collevo.db"))
engine = CollevoEngine(db)

new_students = [
    {
        "username": "ananya_m",
        "name": "Ananya Mishra",
        "programme": "School of Law & Public Policy",
        "year": 3,
        "bio": "Constitutional law enthusiast & National Moot Court finalist. Passionate about IP law in tech.",
        "skills": "Constitutional Law, Legal Research, Moot Court, Debate"
    },
    {
        "username": "karthik_r",
        "name": "Karthik Raman",
        "programme": "B.Tech Computer Science & AI",
        "year": 2,
        "bio": "Web3 & Distributed Systems hobbyist. Loves working with Go, Python and full-stack development.",
        "skills": "Python, Go, React, Distributed Systems, SQL"
    },
    {
        "username": "sneha_b",
        "name": "Sneha Bhat",
        "programme": "B.Sc Biotechnology & Life Sciences",
        "year": 2,
        "bio": "Exploring synthetic biology, genomic sequencing tools, and microbiology lab experiments.",
        "skills": "Genomics, PCR, Bioinformatics, R, Molecular Biology"
    },
    {
        "username": "rohan_g",
        "name": "Rohan Gupta",
        "programme": "BBA Management & Commerce",
        "year": 2,
        "bio": "Student entrepreneur, financial modeling learner, and President of Campus Finance Club.",
        "skills": "Financial Modeling, Excel, Marketing Strategy, Pitch Decks"
    },
    {
        "username": "meera_n",
        "name": "Meera Nair",
        "programme": "B.A. Arts, Humanities & Social Sciences",
        "year": 3,
        "bio": "History buff, Indian philosophy researcher, and campus cultural coordinator.",
        "skills": "Creative Writing, Comparative Literature, Philosophy, History"
    },
    {
        "username": "pranav_k",
        "name": "Pranav Kulkarni",
        "programme": "B.Sc Natural & Applied Sciences",
        "year": 1,
        "bio": "Astrophysics and quantum optics explorer. Member of the University Astronomy Society.",
        "skills": "Astrophysics, Mathematical Physics, MATLAB, Python"
    },
    {
        "username": "tanvi_s",
        "name": "Tanvi Sharma",
        "programme": "B.Tech Electronics & Computing",
        "year": 4,
        "bio": "Final year senior working on VLSI design & FPGA microcontrollers. Placed at Texas Instruments.",
        "skills": "Verilog, Embedded C, FPGA, PCB Design, VLSI"
    },
    {
        "username": "vikram_j",
        "name": "Vikram Joshi",
        "programme": "School of Law & Public Policy",
        "year": 2,
        "bio": "Cyber law, privacy rights, and corporate compliance researcher.",
        "skills": "Cyber Law, Public Policy, Corporate Law, Arbitration"
    },
    {
        "username": "pooja_d",
        "name": "Pooja Desai",
        "programme": "B.Sc Biotechnology & Life Sciences",
        "year": 4,
        "bio": "Senior researcher working on enzyme catalysis for sustainable bio-plastics.",
        "skills": "Enzyme Kinetics, Bio-reactors, Python, Gel Electrophoresis"
    },
    {
        "username": "aditya_v",
        "name": "Aditya Varma",
        "programme": "B.Tech Computer Science & AI",
        "year": 1,
        "bio": "Freshman enthusiastic about competitive programming and open-source contributions.",
        "skills": "C++, Algorithms, Data Structures, Git"
    },
    {
        "username": "shreya_p",
        "name": "Shreya Patel",
        "programme": "BBA Management & Commerce",
        "year": 3,
        "bio": "Data analytics and consumer behavior enthusiast. Currently interning in product consulting.",
        "skills": "Business Analytics, PowerBI, Tableau, Consumer Psychology"
    },
    {
        "username": "varun_s",
        "name": "Varun Sundaram",
        "programme": "B.A. Arts, Humanities & Social Sciences",
        "year": 1,
        "bio": "Interested in International Relations, South Asian diplomacy, and journalistic writing.",
        "skills": "Public Diplomacy, Journalism, Policy Analysis, Content Writing"
    }
]

print("--- Step 1: Adding 12 New Students ---")
password = "password123"

for s in new_students:
    if not engine.users.contains(s["username"]):
        engine.signup(
            username=s["username"],
            password=password,
            name=s["name"],
            programme=s["programme"],
            year=s["year"],
            bio=s["bio"],
            skills=s["skills"]
        )
        print(f"  + Added: @{s['username']} ({s['name']})")
    else:
        print(f"  = Already exists: @{s['username']}")

print("\n--- Step 2: Adding Multi-disciplinary Friend Connections ---")
connections_to_add = [
    # Connect new students to Nishchay (your test account) so your feed and network thrive!
    ("nishchay__thiruvidi", "karthik_r"),
    ("nishchay__thiruvidi", "tanvi_s"),
    ("nishchay__thiruvidi", "ananya_m"),
    ("nishchay__thiruvidi", "rohan_g"),

    # Connect to Navneeth & Hemanth
    ("navneeth__001", "tanvi_s"),
    ("navneeth__001", "karthik_r"),
    ("hemanth__001", "aditya_v"),
    ("hemanth__001", "vikram_j"),

    # Inter-school connections (Law, Tech, Bio, Management, Arts)
    ("ananya_m", "vikram_j"),
    ("ananya_m", "aarav"),
    ("karthik_r", "aditya_v"),
    ("karthik_r", "aarav"),
    ("sneha_b", "bhavna"),
    ("sneha_b", "pooja_d"),
    ("rohan_g", "shreya_p"),
    ("rohan_g", "eshan"),
    ("meera_n", "chirag"),
    ("meera_n", "varun_s"),
    ("tanvi_s", "divya"),
    ("pranav_k", "aditya_v"),
    ("pooja_d", "bhavna"),
    ("shreya_p", "ananya_m")
]

for u1, u2 in connections_to_add:
    try:
        if engine.users.contains(u1) and engine.users.contains(u2):
            if u2 not in engine.graph.get_connections(u1):
                engine.graph.add_connection(u1, u2)
                db.save_connection(u1, u2)
                print(f"  Connected: @{u1} <--> @{u2}")
    except Exception as e:
        print(f"  Connection error for {u1}-{u2}: {e}")

print("\n--- Step 3: Adding Diverse Campus Discussions & Posts ---")
sample_posts = [
    {
        "author": "ananya_m",
        "content": "📢 Calling students from all schools! Our Legal Aid & Policy Clinic is hosting an open workshop this Friday on 'AI, Copyright & Student Creations'. Free entry for Chanakya University students."
    },
    {
        "author": "karthik_r",
        "content": "Building a decentralised student peer-tutoring protocol for our hackathon project. Anyone good with UI design or economics wanting to join our team? DM me!"
    },
    {
        "author": "sneha_b",
        "content": "🔬 Successful DNA isolation experiment in the Biotechnology lab today! Really thankful to the seniors who guided us on micro-pipetting protocols."
    },
    {
        "author": "rohan_g",
        "content": "Starting the Chanakya Student Investment & Venture Club next week. We'll be doing weekly mock pitch decks and startup teardowns. All branches are welcome!"
    },
    {
        "author": "tanvi_s",
        "content": "Tip for junior electronics students: If you're designing digital circuits on Verilog, test your testbenches thoroughly before synthesis on hardware boards. Saves hours of debugging!"
    },
    {
        "author": "meera_n",
        "content": "Working on an essay analyzing traditional folklore across Karnataka and how digital media preserves indigenous narratives. Happy to collaborate with literature enthusiasts."
    },
    {
        "author": "vikram_j",
        "content": "Excited to share that our Chanakya University Moot Court team advanced to the national quarterfinals in New Delhi! Proud moment for the School of Law."
    },
    {
        "author": "aditya_v",
        "content": "Practiced 10 BFS and DFS questions on LeetCode today for our 1st year foundation course. Graph theory is so much more intuitive once you draw it out on paper!"
    },
    {
        "author": "shreya_p",
        "content": "Interesting case study on how fintech apps in Bangalore optimize user retention. Would love to discuss behavioral economics with anyone interested."
    }
]

created_posts = []
for p in sample_posts:
    if engine.users.contains(p["author"]):
        post = engine.create_post(p["author"], p["content"])
        created_posts.append(post)
        print(f"  + Post by @{p['author']}")

print("\n--- Step 4: Adding Realistic Likes and Comments ---")
if len(created_posts) >= 3:
    # Likes & comments on Ananya's legal workshop post
    p0_id = created_posts[0]["id"]
    engine.like_post("nishchay__thiruvidi", p0_id)
    engine.like_post("aarav", p0_id)
    engine.like_post("vikram_j", p0_id)
    engine.add_comment("nishchay__thiruvidi", p0_id, "Will this session cover software licensing and open-source models too?")
    engine.add_comment("ananya_m", p0_id, "Yes Nishchay! We will have a dedicated segment on MIT and GPL licenses.")

    # Likes & comments on Karthik's hackathon post
    p1_id = created_posts[1]["id"]
    engine.like_post("nishchay__thiruvidi", p1_id)
    engine.like_post("navneeth__001", p1_id)
    engine.like_post("aditya_v", p1_id)
    engine.add_comment("nishchay__thiruvidi", p1_id, "Count me in for backend APIs and hardware logic!")

    # Likes on Tanvi's VLSI post
    p4_id = created_posts[4]["id"]
    engine.like_post("divya", p4_id)
    engine.like_post("nishchay__thiruvidi", p4_id)
    engine.add_comment("divya", p4_id, "Couldn't agree more Tanvi, testbenches are lifesavers!")

print("\n=== All 12 accounts and multidisciplinary posts seeded successfully! ===")
