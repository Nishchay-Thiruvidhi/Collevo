class TrieNode:
    # a single node in the trie
    # each node has: children (next characters), is_end flag, and usernames list

    def __init__(self):
        self.children = {}      # maps character -> child TrieNode
        self.is_end = False     # True if a complete word ends here
        self.usernames = []     # usernames linked to this word


class Trie:

    def __init__(self):
        self.root = TrieNode()  # the trie starts with an empty root node

    def insert(self, word, username):
        # insert a word into the trie and link it to a username
        # example: insert("Aarav", "aarav") means searching "aa" will find "aarav"

        word = word.lower()     # make it case-insensitive
        node = self.root

        # walk through each character, creating nodes if needed
        for char in word:
            if char not in node.children:
                node.children[char] = TrieNode()   # create new node
            node = node.children[char]              # move to child

        # mark this node as end of word and store the username
        node.is_end = True
        if username not in node.usernames:
            node.usernames.append(username)

    def search_prefix(self, prefix, limit=10):
        # find all usernames whose word starts with the given prefix
        # returns a list of usernames (max 'limit' results)

        prefix = prefix.lower()
        node = self.root

        # first, navigate to the node where prefix ends
        for char in prefix:
            if char not in node.children:
                return []   # prefix doesn't exist in trie
            node = node.children[char]

        # now collect all usernames from this point onwards using DFS
        results = []
        seen = set()    # avoid duplicate usernames
        self._collect_usernames(node, results, seen, limit)
        return results

    def _collect_usernames(self, node, results, seen, limit):
        # helper function: recursively collect usernames from a subtree
        # this is a DFS (Depth-First Search) on the trie

        # stop if we already have enough results
        if len(results) >= limit:
            return

        # if this node is end of a word, grab its usernames
        if node.is_end:
            for username in node.usernames:
                if username not in seen and len(results) < limit:
                    seen.add(username)
                    results.append(username)

        # go into each child node (sorted so results are in order)
        for char in sorted(node.children.keys()):
            if len(results) >= limit:
                return
            self._collect_usernames(node.children[char], results, seen, limit)

    def remove(self, word, username):
        # remove a username from a word in the trie
        # doesn't delete the nodes (other words might share them)

        word = word.lower()
        node = self.root

        # navigate to the word's end node
        for char in word:
            if char not in node.children:
                return   # word not in trie, nothing to do
            node = node.children[char]

        # remove the username from this word
        if node.is_end and username in node.usernames:
            node.usernames.remove(username)
            # if no usernames left, unmark as end of word
            if not node.usernames:
                node.is_end = False
