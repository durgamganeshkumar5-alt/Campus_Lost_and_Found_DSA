"""
F1: Singly Linked List implemented from scratch.
Used to store and manage all active lost and found item records in memory.
"""


class Node:
    """A single node in the linked list holding one item record (dict)."""

    def __init__(self, data):
        self.data = data
        self.next = None


class ItemLinkedList:
    """Singly Linked List supporting insert, search, update, delete, and traversal."""

    def __init__(self):
        self.head = None
        self.tail = None
        self._count = 0

    def is_empty(self):
        return self.head is None

    def size(self):
        return self._count

    def clear(self):
        self.head = None
        self.tail = None
        self._count = 0

    def insert_end(self, item_data):
        """Add a new item record at the end of the linked list. Time: O(1)."""
        new_node = Node(dict(item_data))
        if self.head is None:
            self.head = new_node
            self.tail = new_node
        else:
            self.tail.next = new_node
            self.tail = new_node
        self._count += 1
        return new_node.data

    def find_by_id(self, item_id):
        """Traverse the list to find a record by ID. Time: O(n)."""
        current = self.head
        while current is not None:
            if current.data.get("id") == item_id:
                return dict(current.data)
            current = current.next
        return None

    def update(self, item_id, updated_fields):
        """Find a node by ID and update its fields in place. Time: O(n)."""
        current = self.head
        while current is not None:
            if current.data.get("id") == item_id:
                current.data.update(updated_fields)
                return dict(current.data)
            current = current.next
        return None

    def delete(self, item_id):
        """Remove a node by ID and return its data (or None). Time: O(n)."""
        prev = None
        current = self.head

        while current is not None:
            if current.data.get("id") == item_id:
                removed_data = dict(current.data)
                if prev is None:
                    # Deleting the head node
                    self.head = current.next
                else:
                    prev.next = current.next

                if current is self.tail:
                    # Update tail if the last node was deleted
                    self.tail = prev

                self._count -= 1
                return removed_data

            prev = current
            current = current.next

        return None

    def to_list(self):
        """Return a Python list of copies of all records in order. Time: O(n)."""
        records = []
        current = self.head
        while current is not None:
            records.append(dict(current.data))
            current = current.next
        return records
