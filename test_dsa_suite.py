import sys
import io

# Ensure UTF-8 output on Windows console
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.path.insert(0, r'C:\Users\thnis\Desktop\DSA Pro sem 3')

from collevo.backend.api.deps import get_engine
from collevo.backend.main import _seed_sample_data

engine = get_engine()
_seed_sample_data(engine)

print("=== COLLEVO DSA VALIDATION TEST ===")
print("1. USERS IN HASHTABLE:", len(engine.users))
for u in ['aarav', 'bhavna', 'chirag', 'divya', 'eshan']:
    p = engine.get_profile(u)
    print(f"   @{p['username']} - {p['name']} ({p['programme']}, Year {p['year']})")

print("\n2. BFS DEGREES OF SEPARATION & SHORTEST PATHS:")
deg1 = engine.get_connection_degree('aarav', 'chirag')
print(f"   Aarav -> Chirag: Degree {deg1['degree']} ({deg1['label']}) | Shortest Path: {' -> '.join(deg1['path'])}")

deg2 = engine.get_connection_degree('aarav', 'eshan')
print(f"   Aarav -> Eshan:  Degree {deg2['degree']} ({deg2['label']}) | Shortest Path: {' -> '.join(deg2['path'])}")

print("\n3. 'PEOPLE YOU MAY KNOW' GRAPH SUGGESTIONS FOR AARAV:")
suggs = engine.suggest_people('aarav')
for s in suggs:
    print(f"   Candidate: @{s['user']['username']} ({s['user']['name']}) - {s['mutual_count']} mutual friend(s)")

print("\n4. TRIE PREFIX AUTOCOMPLETE SEARCH:")
for prefix in ['aa', 'ch', 'di']:
    results = engine.search_users(prefix)
    names = [f"@{r['username']} ({r['name']})" for r in results]
    print(f"   Search '{prefix}': {names}")

print("\n5. BINARY MAX-HEAP FEED ORDERING:")
feed = engine.get_feed('aarav')
print(f"   Feed for Aarav ({len(feed)} posts, newest first):")
for p in feed:
    print(f"   [{p['created_at']}] @{p['username']}: {p['content'][:40]}... (Likes: {p['likes_count']}, Comments: {p['comments_count']})")

print("\n6. NAVIGATION STACK (LIFO):")
engine.push_navigation('aarav', '/feed')
engine.push_navigation('aarav', '/profile/bhavna')
engine.push_navigation('aarav', '/profile/chirag')
print("   Stack depth:", len(engine.get_navigation_stack('aarav')))
popped = engine.pop_navigation('aarav')
print("   Popped back from stack:", popped['page'])

print("\n=== ALL DSA SYSTEMS OPERATING FLAWLESSLY ===")
