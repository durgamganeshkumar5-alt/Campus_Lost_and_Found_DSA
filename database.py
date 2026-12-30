"""
SQLite persistence layer and CampusFindEngine.
The database stores data persistently across restarts, while ALL active
operations (CRUD listing, search, sorting, matching, claim queue, undo stack)
are powered by our custom from-scratch DSA implementations.
"""

import os
import sqlite3
from datetime import datetime

from dsa.linked_list import ItemLinkedList
from dsa.hash_table import HashTable, normalize_text
from dsa.queue_ds import ClaimQueue
from dsa.stack_ds import UndoStack
from seed_data import SEED_ITEMS, SEED_CLAIMS

DEFAULT_DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "campusfind.db")


def get_connection(db_path=DEFAULT_DB_PATH):
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db_path=DEFAULT_DB_PATH):
    """Create tables if they do not exist, and seed initial synthetic data once."""
    conn = get_connection(db_path)
    try:
        cursor = conn.cursor()

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS items (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                category TEXT NOT NULL,
                description TEXT DEFAULT '',
                location TEXT NOT NULL,
                date TEXT NOT NULL,
                report_type TEXT NOT NULL CHECK(report_type IN ('lost', 'found')),
                status TEXT NOT NULL CHECK(status IN ('active', 'recovered')),
                created_at TEXT NOT NULL
            )
        """)

        cursor.execute("""
            CREATE TABLE IF NOT EXISTS deleted_items (
                stack_id INTEGER PRIMARY KEY AUTOINCREMENT,
                item_id TEXT NOT NULL,
                name TEXT NOT NULL,
                category TEXT NOT NULL,
                description TEXT DEFAULT '',
                location TEXT NOT NULL,
                date TEXT NOT NULL,
                report_type TEXT NOT NULL,
                status TEXT NOT NULL,
                deleted_at TEXT NOT NULL
            )
        """)

        # Note: item_id intentionally omits ON DELETE CASCADE/RESTRICT so F6 Undo Stack
        # can move an item temporarily to deleted_items without destroying claim history.
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS claims (
                claim_id INTEGER PRIMARY KEY AUTOINCREMENT,
                item_id TEXT NOT NULL,
                item_name TEXT NOT NULL,
                claimant_name TEXT NOT NULL,
                contact_info TEXT NOT NULL,
                proof_description TEXT NOT NULL,
                status TEXT NOT NULL CHECK(status IN ('pending', 'approved', 'rejected')),
                reviewer_note TEXT DEFAULT '',
                created_at TEXT NOT NULL,
                reviewed_at TEXT
            )
        """)

        # Seed only when the database has never been populated
        cursor.execute("SELECT COUNT(*) FROM items")
        item_count = cursor.fetchone()[0]
        cursor.execute("SELECT COUNT(*) FROM deleted_items")
        deleted_count = cursor.fetchone()[0]

        if item_count == 0 and deleted_count == 0:
            now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            for item in SEED_ITEMS:
                cursor.execute(
                    """
                    INSERT INTO items (id, name, category, description, location, date, report_type, status, created_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        item["id"],
                        item["name"],
                        item["category"],
                        item["description"],
                        item["location"],
                        item["date"],
                        item["report_type"],
                        item["status"],
                        now_str,
                    ),
                )

            for claim in SEED_CLAIMS:
                reviewed_at = now_str if claim["status"] != "pending" else None
                cursor.execute(
                    """
                    INSERT INTO claims (item_id, item_name, claimant_name, contact_info, proof_description, status, reviewer_note, created_at, reviewed_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        claim["item_id"],
                        claim["item_name"],
                        claim["claimant_name"],
                        claim["contact_info"],
                        claim["proof_description"],
                        claim["status"],
                        claim["reviewer_note"],
                        now_str,
                        reviewed_at,
                    ),
                )

        conn.commit()
    finally:
        conn.close()


class CampusFindEngine:
    """
    Central engine holding all in-memory DSA structures kept in sync with SQLite:
    - items_list: ItemLinkedList (F1)
    - id_table: HashTable (F2 exact lookup by ID)
    - name_table: HashTable (F2 exact lookup by normalized name -> list of items)
    - category_table: HashTable (F4 found items indexed by category)
    - claim_queue: ClaimQueue (F5 FIFO pending claims)
    - undo_stack: UndoStack (F6 LIFO deleted items)
    """

    def __init__(self, db_path=DEFAULT_DB_PATH):
        self.db_path = db_path
        init_db(self.db_path)

        self.items_list = ItemLinkedList()
        self.id_table = HashTable(capacity=53)
        self.name_table = HashTable(capacity=53)
        self.category_table = HashTable(capacity=19)
        self.claim_queue = ClaimQueue()
        self.undo_stack = UndoStack()

        self.load_all_from_db()

    def load_all_from_db(self):
        """Load items, pending claims, and deleted stack from SQLite into DSA structures."""
        conn = get_connection(self.db_path)
        try:
            cursor = conn.cursor()

            # 1. Load active/recovered items into Linked List and build Hash Tables
            self.items_list.clear()
            cursor.execute("SELECT * FROM items ORDER BY id ASC")
            for row in cursor.fetchall():
                self.items_list.insert_end(dict(row))
            self.rebuild_hash_indexes()

            # 2. Load pending claims into FIFO ClaimQueue (oldest first)
            self.claim_queue.clear()
            cursor.execute("SELECT * FROM claims WHERE status = 'pending' ORDER BY claim_id ASC")
            for row in cursor.fetchall():
                self.claim_queue.enqueue(dict(row))

            # 3. Load deleted items into LIFO UndoStack (oldest pushed first -> newest on top)
            self.undo_stack.clear()
            cursor.execute("SELECT * FROM deleted_items ORDER BY stack_id ASC")
            for row in cursor.fetchall():
                row_dict = dict(row)
                item_record = {
                    "stack_id": row_dict["stack_id"],
                    "id": row_dict["item_id"],
                    "name": row_dict["name"],
                    "category": row_dict["category"],
                    "description": row_dict["description"],
                    "location": row_dict["location"],
                    "date": row_dict["date"],
                    "report_type": row_dict["report_type"],
                    "status": row_dict["status"],
                    "deleted_at": row_dict["deleted_at"],
                }
                self.undo_stack.push(item_record)
        finally:
            conn.close()

    def rebuild_hash_indexes(self):
        """Rebuild ID, normalized name, and category hash tables from the Linked List."""
        self.id_table.clear()
        self.name_table.clear()
        self.category_table.clear()

        for item in self.items_list.to_list():
            # Index by uppercase Item ID
            self.id_table.put(item["id"].upper(), item)

            # Index by normalized item name (list value supports duplicate names)
            norm_name = normalize_text(item["name"])
            self.name_table.append_to_list_value(norm_name, item)

            # F4: Index active FOUND items by normalized category
            if item["report_type"] == "found" and item["status"] == "active":
                norm_cat = normalize_text(item["category"])
                self.category_table.append_to_list_value(norm_cat, item)

    def generate_next_id(self):
        """Generate the next unique ID like CF1061."""
        conn = get_connection(self.db_path)
        try:
            cursor = conn.cursor()
            max_num = 1000

            cursor.execute("SELECT id FROM items")
            for (item_id,) in cursor.fetchall():
                if item_id.startswith("CF") and item_id[2:].isdigit():
                    max_num = max(max_num, int(item_id[2:]))

            cursor.execute("SELECT item_id FROM deleted_items")
            for (item_id,) in cursor.fetchall():
                if item_id.startswith("CF") and item_id[2:].isdigit():
                    max_num = max(max_num, int(item_id[2:]))
        finally:
            conn.close()
        return f"CF{max_num + 1}"

    # --- F1: CRUD Operations ---

    def add_item(self, name, category, description, location, item_date, report_type):
        new_id = self.generate_next_id()
        now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        record = {
            "id": new_id,
            "name": name.strip(),
            "category": category.strip(),
            "description": (description or "").strip(),
            "location": location.strip(),
            "date": item_date.strip(),
            "report_type": report_type.strip().lower(),
            "status": "active",
            "created_at": now_str,
        }

        conn = get_connection(self.db_path)
        try:
            conn.execute(
                """
                INSERT INTO items (id, name, category, description, location, date, report_type, status, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    record["id"],
                    record["name"],
                    record["category"],
                    record["description"],
                    record["location"],
                    record["date"],
                    record["report_type"],
                    record["status"],
                    record["created_at"],
                ),
            )
            conn.commit()
        finally:
            conn.close()

        # Insert into Linked List and update Hash Tables
        self.items_list.insert_end(record)
        self.rebuild_hash_indexes()
        return record

    def update_item(self, item_id, updates):
        existing = self.items_list.find_by_id(item_id)
        if existing is None:
            return None

        allowed_fields = ["name", "category", "description", "location", "date", "report_type", "status"]
        clean_updates = {}
        for field in allowed_fields:
            if field in updates and updates[field] is not None:
                val = str(updates[field]).strip()
                if field in ("report_type", "status"):
                    val = val.lower()
                clean_updates[field] = val

        if not clean_updates:
            return existing

        set_clause = ", ".join(f"{col} = ?" for col in clean_updates.keys())
        values = list(clean_updates.values()) + [item_id]

        conn = get_connection(self.db_path)
        try:
            conn.execute(f"UPDATE items SET {set_clause} WHERE id = ?", values)
            conn.commit()
        finally:
            conn.close()

        updated_record = self.items_list.update(item_id, clean_updates)
        self.rebuild_hash_indexes()
        return updated_record

    def delete_item(self, item_id):
        # Verify existence before committing DB transaction
        existing = self.items_list.find_by_id(item_id)
        if existing is None:
            return None

        deleted_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        conn = get_connection(self.db_path)
        try:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM items WHERE id = ?", (item_id,))
            cursor.execute(
                """
                INSERT INTO deleted_items (item_id, name, category, description, location, date, report_type, status, deleted_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    existing["id"],
                    existing["name"],
                    existing["category"],
                    existing.get("description", ""),
                    existing["location"],
                    existing["date"],
                    existing["report_type"],
                    existing["status"],
                    deleted_at,
                ),
            )
            stack_id = cursor.lastrowid
            conn.commit()
        finally:
            conn.close()

        # Synchronize in-memory Linked List (F1), LIFO UndoStack (F6), and Hash Tables
        removed = self.items_list.delete(item_id)
        if removed is None:
            removed = existing
        removed["stack_id"] = stack_id
        removed["deleted_at"] = deleted_at
        self.undo_stack.push(removed)
        self.rebuild_hash_indexes()
        return removed

    # --- F6: Undo Delete (LIFO) ---

    def undo_last_delete(self):
        top_item = self.undo_stack.peek()
        if top_item is None:
            return None

        now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        conn = get_connection(self.db_path)
        try:
            # Guard against duplicate IDs if the same ID somehow already exists in items
            existing_row = conn.execute(
                "SELECT id FROM items WHERE id = ?",
                (top_item["id"],),
            ).fetchone()
            conn.execute(
                "DELETE FROM deleted_items WHERE stack_id = ?",
                (top_item["stack_id"],),
            )
            if existing_row is None:
                conn.execute(
                    """
                    INSERT INTO items (id, name, category, description, location, date, report_type, status, created_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        top_item["id"],
                        top_item["name"],
                        top_item["category"],
                        top_item.get("description", ""),
                        top_item["location"],
                        top_item["date"],
                        top_item["report_type"],
                        top_item["status"],
                        now_str,
                    ),
                )
            conn.commit()
        finally:
            conn.close()

        restored = self.undo_stack.pop()
        if self.items_list.find_by_id(restored["id"]) is not None:
            return self.items_list.find_by_id(restored["id"])

        active_record = {
            "id": restored["id"],
            "name": restored["name"],
            "category": restored["category"],
            "description": restored.get("description", ""),
            "location": restored["location"],
            "date": restored["date"],
            "report_type": restored["report_type"],
            "status": restored["status"],
            "created_at": now_str,
        }
        self.items_list.insert_end(active_record)
        self.rebuild_hash_indexes()
        return active_record

    # --- F5: Claim Queue (FIFO) ---

    def submit_claim(self, item_id, claimant_name, contact_info, proof_description):
        item = self.id_table.get(item_id.strip().upper())
        if item is None:
            return None, "Item not found."
        if item["report_type"] != "found":
            return None, "Claims can only be submitted for FOUND items."
        if item["status"] != "active":
            return None, "This item has already been recovered."

        # Prevent identical duplicate pending claim (double-click protection)
        norm_claimant = normalize_text(claimant_name)
        norm_contact = normalize_text(contact_info)
        norm_proof = normalize_text(proof_description)
        for pending in self.claim_queue.to_list():
            if (
                pending["item_id"] == item["id"]
                and normalize_text(pending["claimant_name"]) == norm_claimant
                and normalize_text(pending["contact_info"]) == norm_contact
                and normalize_text(pending["proof_description"]) == norm_proof
            ):
                return None, f"A duplicate pending claim already exists (#{pending['claim_id']})."

        now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        conn = get_connection(self.db_path)
        try:
            cursor = conn.cursor()
            cursor.execute(
                """
                INSERT INTO claims (item_id, item_name, claimant_name, contact_info, proof_description, status, reviewer_note, created_at, reviewed_at)
                VALUES (?, ?, ?, ?, ?, 'pending', '', ?, NULL)
                """,
                (
                    item["id"],
                    item["name"],
                    claimant_name.strip(),
                    contact_info.strip(),
                    proof_description.strip(),
                    now_str,
                ),
            )
            claim_id = cursor.lastrowid
            conn.commit()
        finally:
            conn.close()

        claim_record = {
            "claim_id": claim_id,
            "item_id": item["id"],
            "item_name": item["name"],
            "claimant_name": claimant_name.strip(),
            "contact_info": contact_info.strip(),
            "proof_description": proof_description.strip(),
            "status": "pending",
            "reviewer_note": "",
            "created_at": now_str,
            "reviewed_at": None,
        }
        self.claim_queue.enqueue(claim_record)
        return claim_record, None

    def process_front_claim(self, decision, reviewer_note=""):
        """Dequeue and process the front pending claim strictly in FIFO order."""
        decision = decision.strip().lower()
        if decision not in ("approved", "rejected"):
            return None, "Decision must be 'approved' or 'rejected'."

        front_claim = self.claim_queue.peek()
        if front_claim is None:
            return None, "Claim queue is empty. No pending claims to process."

        # If approving, make sure the item still exists, is a FOUND item, and is active
        if decision == "approved":
            target_item = self.id_table.get(front_claim["item_id"].upper())
            if target_item is None:
                return None, "The referenced item was deleted. Please reject this claim or restore the item first."
            if target_item["report_type"] != "found":
                return None, "The referenced item is no longer marked as FOUND. Please reject this claim."
            if target_item["status"] == "recovered":
                return None, "This item is already marked as recovered. Please reject this duplicate claim."

        reviewed_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        conn = get_connection(self.db_path)
        try:
            conn.execute(
                "UPDATE claims SET status = ?, reviewer_note = ?, reviewed_at = ? WHERE claim_id = ?",
                (decision, reviewer_note.strip(), reviewed_at, front_claim["claim_id"]),
            )
            if decision == "approved":
                conn.execute(
                    "UPDATE items SET status = 'recovered' WHERE id = ?",
                    (front_claim["item_id"],),
                )
            conn.commit()
        finally:
            conn.close()

        dequeued = self.claim_queue.dequeue()
        if decision == "approved":
            self.items_list.update(dequeued["item_id"], {"status": "recovered"})
            self.rebuild_hash_indexes()

        dequeued["status"] = decision
        dequeued["reviewer_note"] = reviewer_note.strip()
        dequeued["reviewed_at"] = reviewed_at
        return dequeued, None

    def get_processed_claims(self):
        conn = get_connection(self.db_path)
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM claims WHERE status != 'pending' ORDER BY claim_id DESC")
            rows = [dict(row) for row in cursor.fetchall()]
        finally:
            conn.close()
        return rows

    def get_dashboard_summary(self):
        all_items = self.items_list.to_list()
        total = len(all_items)
        lost = sum(1 for item in all_items if item["report_type"] == "lost")
        found = sum(1 for item in all_items if item["report_type"] == "found")
        recovered = sum(1 for item in all_items if item["status"] == "recovered")

        # Recently reported items (sorted by date descending, then ID descending)
        recent = sorted(all_items, key=lambda x: (x["date"], x["id"]), reverse=True)[:10]

        return {
            "total_items": total,
            "lost_items": lost,
            "found_items": found,
            "recovered_items": recovered,
            "pending_claims": self.claim_queue.size(),
            "undo_stack_size": self.undo_stack.size(),
            "recent_items": recent,
            "hash_stats": {
                "id_table": self.id_table.stats(),
                "name_table": self.name_table.stats(),
                "category_table": self.category_table.stats(),
            },
        }
