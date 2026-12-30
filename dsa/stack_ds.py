"""
F6: LIFO Stack implemented from scratch using linked nodes.
Used to store deleted item records so the most recently deleted item
can be restored first (Last-In, First-Out).
"""


class StackNode:
    """Single node in the linked stack."""

    def __init__(self, data):
        self.data = data
        self.next = None


class UndoStack:
    """Last-In, First-Out (LIFO) Stack with O(1) push and pop."""

    def __init__(self):
        self.top = None
        self._count = 0

    def is_empty(self):
        return self.top is None

    def size(self):
        return self._count

    def clear(self):
        self.top = None
        self._count = 0

    def push(self, item_data):
        """Push a deleted item onto the top of the stack. Time: O(1)."""
        new_node = StackNode(dict(item_data))
        new_node.next = self.top
        self.top = new_node
        self._count += 1
        return new_node.data

    def pop(self):
        """Remove and return the most recently deleted item. Time: O(1)."""
        if self.top is None:
            return None
        removed = self.top.data
        self.top = self.top.next
        self._count -= 1
        return dict(removed)

    def peek(self):
        """Return the top deleted item without removing it. Time: O(1)."""
        if self.top is None:
            return None
        return dict(self.top.data)

    def to_list(self):
        """Return all deleted items from top (most recent) to bottom."""
        result = []
        current = self.top
        position = 1
        while current is not None:
            entry = dict(current.data)
            entry["stack_position"] = position
            result.append(entry)
            current = current.next
            position += 1
        return result
