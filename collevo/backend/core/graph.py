from .queue_ds import Queue   # we use our own Queue for BFS


class Graph:

    def __init__(self):
        # adjacency list - stores accepted connections (undirected)
        # format: {username: set of connected usernames}
        self.adj_list = {}

        # pending requests - who sent ME a request?
        # format: {to_user: set of from_users}
        self.pending = {}

        # sent requests - who have I sent a request TO?
        # format: {from_user: set of to_users}
        self.sent_requests = {}

    # --- Adding and Removing Users ---

    def add_user(self, username):
        # add a new user node to the graph
        # initialize empty sets for their connections and requests
        if username not in self.adj_list:
            self.adj_list[username] = set()#should study this..i mean what is this set()part and where is it i mean in the db ow what??
        if username not in self.pending:
            self.pending[username] = set()
        if username not in self.sent_requests:
            self.sent_requests[username] = set()

    def remove_user(self, username):
        # remove a user and all their connections/requests

        # first remove them from all their friends' sets
        if username in self.adj_list:
            for neighbor in self.adj_list[username]:
                self.adj_list[neighbor].discard(username)  # discard = remove without error
            del self.adj_list[username]

        # clean up pending requests
        if username in self.pending:
            for sender in self.pending[username]:
                if sender in self.sent_requests:
                    self.sent_requests[sender].discard(username)
            del self.pending[username]

        if username in self.sent_requests:
            for recipient in self.sent_requests[username]:
                if recipient in self.pending:
                    self.pending[recipient].discard(username)
            del self.sent_requests[username]

        # also clean them from everyone else's pending/sent
        for user in list(self.pending.keys()):
            self.pending[user].discard(username)
        for user in list(self.sent_requests.keys()):
            self.sent_requests[user].discard(username)

    # --- Connection Requests (Directed Edges) ---

    def send_request(self, from_user, to_user):
        # from_user wants to connect with to_user
        # this creates a DIRECTED edge (one-way, not yet accepted)
        if to_user not in self.pending:
            self.pending[to_user] = set()
        if from_user not in self.sent_requests:
            self.sent_requests[from_user] = set()

        self.pending[to_user].add(from_user)
        self.sent_requests[from_user].add(to_user)

    def cancel_request(self, from_user, to_user):
        # cancel a pending request (remove from both sides)
        if to_user in self.pending:
            self.pending[to_user].discard(from_user)
        if from_user in self.sent_requests:
            self.sent_requests[from_user].discard(to_user)

    def accept_request(self, from_user, to_user):
        # accept request = remove pending + create undirected connection
        self.cancel_request(from_user, to_user)    # step 1: remove pending
        self.add_connection(from_user, to_user)     # step 2: add real connection

    def reject_request(self, from_user, to_user):
        # reject = just remove the pending request, no connection created
        self.cancel_request(from_user, to_user)

    # --- Connections (Undirected Edges) ---

    def add_connection(self, user1, user2):
        # add an undirected edge between two users
        # undirected means: if A is connected to B, then B is also connected to A
        if user1 not in self.adj_list:
            self.adj_list[user1] = set()
        if user2 not in self.adj_list:
            self.adj_list[user2] = set()

        self.adj_list[user1].add(user2)
        self.adj_list[user2].add(user1)

    def remove_connection(self, user1, user2):
        # remove the undirected edge between two users
        if user1 in self.adj_list:
            self.adj_list[user1].discard(user2)
        if user2 in self.adj_list:
            self.adj_list[user2].discard(user1)

    # --- Query Methods ---

    def get_connections(self, username):
        # return all users directly connected to this user
        return self.adj_list.get(username, set())

    def get_pending_requests(self, username):
        # return who has sent connection requests TO this user
        return self.pending.get(username, set())

    def get_sent_requests(self, username):
        # return who this user has sent requests TO
        return self.sent_requests.get(username, set())

    def get_mutual_connections(self, user1, user2):
        # mutual connections = friends in common
        # we use set intersection (&) to find common elements
        friends_of_user1 = self.adj_list.get(user1, set())
        friends_of_user2 = self.adj_list.get(user2, set())
        return friends_of_user1 & friends_of_user2

    # --- BFS Shortest Path ---

    def bfs_shortest_path(self, start, end):
        # BFS = Breadth-First Search
        # it explores the graph LEVEL BY LEVEL using a Queue
        # this guarantees we find the SHORTEST path first
        #
        # returns: (degree, path_list)
        #   degree = number of edges in path (1st degree, 2nd degree, etc.)
        #   path = list of usernames from start to end
        # returns (None, []) if no path exists

        if start == end:
            return (0, [start])

        if start not in self.adj_list or end not in self.adj_list:
            return (None, [])

        # keep track of which users we already visited (avoid infinite loops)
        visited = set()
        visited.add(start)

        # our custom Queue stores (current_user, path_so_far) pairs
        queue = Queue()
        queue.enqueue((start, [start]))

        # keep going until queue is empty
        while not queue.is_empty():
            current, path = queue.dequeue()

            # look at all neighbors (friends) of current user
            for neighbor in self.adj_list.get(current, set()):
                if neighbor not in visited:
                    new_path = path + [neighbor]

                    # found the target! return the result
                    if neighbor == end:
                        degree = len(new_path) - 1
                        return (degree, new_path)

                    # mark as visited and add to queue for next level
                    visited.add(neighbor)
                    queue.enqueue((neighbor, new_path))

        # if we get here, there's no path between the two users
        return (None, [])

    # --- Friend Suggestions (Friends of Friends) ---

    def suggest_people(self, username, limit=10):
        # suggest people the user might know
        # algorithm: look at friends-of-friends who are NOT already my friend
        # rank them by how many mutual friends we have

        if username not in self.adj_list:
            return []

        my_friends = self.adj_list[username]

        # count how many times each friend-of-friend appears
        # more appearances = more mutual friends
        suggestion_counts = {}

        for friend in my_friends:
            for friend_of_friend in self.adj_list.get(friend, set()):
                # skip myself and people already my friend
                if friend_of_friend != username and friend_of_friend not in my_friends:
                    if friend_of_friend not in suggestion_counts:
                        suggestion_counts[friend_of_friend] = 0
                    suggestion_counts[friend_of_friend] += 1

        # sort by mutual count (highest first), then alphabetically for ties
        suggestions = sorted(
            suggestion_counts.items(),
            key=lambda x: (-x[1], x[0])
        )

        return suggestions[:limit]
