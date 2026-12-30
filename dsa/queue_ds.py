"""
F5: FIFO Queue implemented from scratch using linked nodes.
Used to process item claim requests strictly in First-In, First-Out order.
"""


class QueueNode:
    """Single node in the linked queue."""

    def __init__(self, data):
        self.data = data
        self.next = None


class ClaimQueue:
    """First-In, First-Out (FIFO) Queue with O(1) enqueue and dequeue."""

    def __init__(self):
        self.front = None
        self.rear = None
        self._count = 0

    def is_empty(self):
        return self.front is None

    def size(self):
        return self._count

    def clear(self):
        self.front = None
        self.rear = None
        self._count = 0

    def enqueue(self, claim_data):
        """Add a claim request to the rear of the queue. Time: O(1)."""
        new_node = QueueNode(dict(claim_data))
        if self.rear is None:
            self.front = new_node
            self.rear = new_node
        else:
            self.rear.next = new_node
            self.rear = new_node
        self._count += 1
        return new_node.data

    def dequeue(self):
        """Remove and return the oldest claim from the front. Time: O(1)."""
        if self.front is None:
            return None
        removed = self.front.data
        self.front = self.front.next
        if self.front is None:
            self.rear = None
        self._count -= 1
        return dict(removed)

    def peek(self):
        """Return the front claim without removing it. Time: O(1)."""
        if self.front is None:
            return None
        return dict(self.front.data)

    def to_list(self):
        """Return all pending claims from front (next to process) to rear."""
        result = []
        current = self.front
        position = 1
        while current is not None:
            entry = dict(current.data)
            entry["queue_position"] = position
            result.append(entry)
            current = current.next
            position += 1
        return result
