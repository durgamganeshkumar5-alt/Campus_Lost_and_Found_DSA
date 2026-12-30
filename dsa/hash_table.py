"""
F2 & F4: Hash Table implemented from scratch using Separate Chaining.
Handles collisions by storing a list (chain) of (key, value) pairs in each bucket.
"""


def normalize_text(text):
    """Normalize text for case-insensitive and whitespace-safe hashing/matching."""
    if text is None:
        return ""
    return " ".join(str(text).strip().lower().split())


class HashTable:
    """Custom Hash Table with separate chaining for collision handling."""

    def __init__(self, capacity=31):
        self.capacity = capacity
        # Each bucket is a list of [key, value] pairs
        self.buckets = [[] for _ in range(self.capacity)]
        self._size = 0

    def _hash(self, key):
        """Simple polynomial rolling hash function returning bucket index."""
        key_str = str(key)
        hash_value = 0
        for ch in key_str:
            hash_value = (hash_value * 31 + ord(ch)) % self.capacity
        return hash_value

    def clear(self):
        self.buckets = [[] for _ in range(self.capacity)]
        self._size = 0

    def size(self):
        return self._size

    def put(self, key, value):
        """Insert or update a key-value pair. Average Time: O(1)."""
        index = self._hash(key)
        bucket = self.buckets[index]

        for pair in bucket:
            if pair[0] == key:
                pair[1] = value
                return index

        bucket.append([key, value])
        self._size += 1
        return index

    def get(self, key):
        """Retrieve the value for a key, or None if missing. Average Time: O(1)."""
        index = self._hash(key)
        bucket = self.buckets[index]

        for pair in bucket:
            if pair[0] == key:
                return pair[1]
        return None

    def get_with_metrics(self, key):
        """
        Retrieve value along with bucket index, number of probes/comparisons,
        and whether a collision occurred in that bucket.
        """
        index = self._hash(key)
        bucket = self.buckets[index]
        comparisons = 0

        for pair in bucket:
            comparisons += 1
            if pair[0] == key:
                return {
                    "found": True,
                    "value": pair[1],
                    "bucket_index": index,
                    "bucket_length": len(bucket),
                    "collision_in_bucket": len(bucket) > 1,
                    "comparisons": comparisons,
                }

        return {
            "found": False,
            "value": None,
            "bucket_index": index,
            "bucket_length": len(bucket),
            "collision_in_bucket": len(bucket) > 0,
            "comparisons": comparisons,
        }

    def delete(self, key):
        """Delete a key from the hash table if present. Returns True if removed."""
        index = self._hash(key)
        bucket = self.buckets[index]

        for i, pair in enumerate(bucket):
            if pair[0] == key:
                bucket.pop(i)
                self._size -= 1
                return True
        return False

    def append_to_list_value(self, key, item):
        """
        Helper for multi-value indexes (e.g., duplicate item names or categories).
        Stores a Python list of items under a single key.
        """
        existing = self.get(key)
        if existing is None:
            self.put(key, [item])
        else:
            existing.append(item)

    def remove_from_list_value(self, key, item_id):
        """Remove an item with matching 'id' from a list stored under key."""
        existing = self.get(key)
        if existing is None:
            return False

        new_list = [entry for entry in existing if entry.get("id") != item_id]
        if len(new_list) == len(existing):
            return False

        if len(new_list) == 0:
            self.delete(key)
        else:
            self.put(key, new_list)
        return True

    def stats(self):
        """Return simple hash table statistics useful for explanation and testing."""
        used_buckets = 0
        collision_buckets = 0
        total_collisions = 0
        max_chain = 0

        for bucket in self.buckets:
            length = len(bucket)
            if length > 0:
                used_buckets += 1
            if length > 1:
                collision_buckets += 1
                total_collisions += length - 1
            if length > max_chain:
                max_chain = length

        load_factor = round(self._size / self.capacity, 3) if self.capacity else 0
        return {
            "capacity": self.capacity,
            "keys_stored": self._size,
            "used_buckets": used_buckets,
            "collision_buckets": collision_buckets,
            "total_collisions": total_collisions,
            "max_chain_length": max_chain,
            "load_factor": load_factor,
        }
