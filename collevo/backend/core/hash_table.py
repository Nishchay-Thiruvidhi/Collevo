class HashTable:

    def __init__(self, capacity=256):
        # capacity = how many buckets (slots) in our table
        self.capacity = capacity

        # each bucket is a list of (key, value) pairs
        # this is the "chain" in separate chaining
        self.buckets = [[] for _ in range(capacity)]

        # keep track of how many items we have
        self.count = 0

    def _hash(self, key):
        # hash function: convert a string key into a bucket index
        # we multiply each character's ASCII code by its position
        # then take mod to keep it within our bucket range
        hash_value = 0
        for i, char in enumerate(key):
            hash_value += ord(char) * (i + 1)
        return hash_value % self.capacity

    def put(self, key, value):
        # insert or update a key-value pair
        index = self._hash(key)
        bucket = self.buckets[index]

        # check if key already exists in this bucket
        for i in range(len(bucket)):
            k, v = bucket[i]
            if k == key:
                # key exists, update the value
                bucket[i] = (key, value)
                return

        # key not found, add new entry to the chain
        bucket.append((key, value))
        self.count += 1

    def get(self, key):
        # find and return the value for a given key
        # returns None if key not found
        index = self._hash(key)
        bucket = self.buckets[index]

        for k, v in bucket:
            if k == key:
                return v

        return None

    def remove(self, key):
        # remove a key-value pair from the table
        # returns True if removed, False if key not found
        index = self._hash(key)
        bucket = self.buckets[index]

        for i in range(len(bucket)):
            k, v = bucket[i]
            if k == key:
                bucket.pop(i)
                self.count -= 1
                return True

        return False

    def contains(self, key):
        # check if a key exists in the table
        index = self._hash(key)
        bucket = self.buckets[index]

        for k, v in bucket:
            if k == key:
                return True

        return False

    def keys(self):
        # return a list of all keys
        all_keys = []
        for bucket in self.buckets:
            for k, v in bucket:
                all_keys.append(k)
        return all_keys

    def values(self):
        # return a list of all values
        all_values = []
        for bucket in self.buckets:
            for k, v in bucket:
                all_values.append(v)
        return all_values

    def items(self):
        # return a list of all (key, value) pairs
        all_items = []
        for bucket in self.buckets:
            for k, v in bucket:
                all_items.append((k, v))
        return all_items

    def __len__(self):
        # lets us use len(hash_table) to get count
        return self.count
