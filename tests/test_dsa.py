"""
Unit tests for all 7 CampusFind DSA modules and edge cases.
Run with: python -m unittest discover -s tests -v
"""

import os
import tempfile
import unittest

from dsa.linked_list import ItemLinkedList
from dsa.hash_table import HashTable, normalize_text
from dsa.search import linear_search, hash_lookup_by_id, hash_lookup_by_name
from dsa.sorting import bubble_sort, insertion_sort, compare_sorts
from dsa.matching import find_matches_for_lost_item
from dsa.queue_ds import ClaimQueue
from dsa.stack_ds import UndoStack
from dsa.performance import run_performance_benchmarks
from database import CampusFindEngine
from seed_data import SEED_ITEMS


class TestCampusFindDSA(unittest.TestCase):
    def test_seed_dataset_requirements(self):
        self.assertGreaterEqual(len(SEED_ITEMS), 50)
        names = [item["name"] for item in SEED_ITEMS]
        # Must include duplicate names
        self.assertGreater(len(names), len(set(names)))

    def test_f1_linked_list_crud(self):
        ll = ItemLinkedList()
        self.assertTrue(ll.is_empty())
        ll.insert_end({"id": "CF1", "name": "Key", "category": "Keys"})
        ll.insert_end({"id": "CF2", "name": "Book", "category": "Books"})
        self.assertEqual(ll.size(), 2)
        self.assertEqual(ll.find_by_id("CF2")["name"], "Book")

        updated = ll.update("CF1", {"name": "Room Key"})
        self.assertEqual(updated["name"], "Room Key")

        removed = ll.delete("CF2")
        self.assertEqual(removed["id"], "CF2")
        self.assertEqual(ll.size(), 1)
        self.assertIsNone(ll.delete("MISSING"))

    def test_f2_linear_search_and_hash_collisions(self):
        # Small capacity forces collisions to verify separate chaining
        ht = HashTable(capacity=3)
        name_ht = HashTable(capacity=5)
        items = [
            {"id": "CF1001", "name": "Black Water Bottle", "category": "Bottle"},
            {"id": "CF1002", "name": "Black Water Bottle", "category": "Bottle"},
            {"id": "CF1003", "name": "Casio Calculator", "category": "Electronics"},
            {"id": "CF1004", "name": "USB Flash Drive", "category": "Electronics"},
        ]
        for item in items:
            ht.put(item["id"], item)
            name_ht.append_to_list_value(normalize_text(item["name"]), item)

        self.assertGreater(ht.stats()["total_collisions"], 0)
        self.assertTrue(hash_lookup_by_id(ht, "CF1003")["found"])
        self.assertFalse(hash_lookup_by_id(ht, "CF9999")["found"])

        dup_lookup = hash_lookup_by_name(name_ht, "  black   WATER bottle ")
        self.assertEqual(dup_lookup["count"], 2)

        lin_ok = linear_search(items, name_query="bottle", category_query="Bottle")
        self.assertEqual(lin_ok["count"], 2)

        lin_miss = linear_search(items, name_query="Violin")
        self.assertEqual(lin_miss["count"], 0)
        self.assertEqual(lin_miss["comparisons"], len(items))

    def test_f3_sorting_algorithms_match(self):
        sample = SEED_ITEMS[:20]
        cmp_name = compare_sorts(sample, field="name", descending=False)
        self.assertTrue(cmp_name["outputs_match"])

        cmp_date = compare_sorts(sample, field="date", descending=True)
        self.assertTrue(cmp_date["outputs_match"])

        b_res = bubble_sort(sample, field="name")
        i_res = insertion_sort(sample, field="name")
        self.assertEqual(
            [normalize_text(x["name"]) for x in b_res["results"]],
            [normalize_text(x["name"]) for x in i_res["results"]],
        )

    def test_f4_category_hash_matching(self):
        cat_table = HashTable(capacity=11)
        for item in SEED_ITEMS:
            if item["report_type"] == "found" and item["status"] == "active":
                cat_table.append_to_list_value(normalize_text(item["category"]), item)

        lost_bottle = next(x for x in SEED_ITEMS if x["id"] == "CF1001")
        matches = find_matches_for_lost_item(lost_bottle, cat_table)
        self.assertGreaterEqual(len(matches), 1)
        self.assertEqual(matches[0]["found_item"]["id"], "CF1002")
        self.assertGreaterEqual(len(matches[0]["reasons"]), 2)

        # No-match case
        lost_violin = next(x for x in SEED_ITEMS if x["id"] == "CF1027")
        no_matches = find_matches_for_lost_item(lost_violin, cat_table)
        self.assertEqual(len(no_matches), 0)

    def test_f5_claim_queue_fifo(self):
        q = ClaimQueue()
        self.assertTrue(q.is_empty())
        self.assertIsNone(q.dequeue())

        q.enqueue({"claim_id": 1, "item_id": "CF1002"})
        q.enqueue({"claim_id": 2, "item_id": "CF1009"})
        self.assertEqual(q.size(), 2)
        self.assertEqual(q.peek()["claim_id"], 1)
        self.assertEqual(q.dequeue()["claim_id"], 1)
        self.assertEqual(q.dequeue()["claim_id"], 2)
        self.assertTrue(q.is_empty())

    def test_f6_undo_stack_lifo(self):
        st = UndoStack()
        self.assertTrue(st.is_empty())
        self.assertIsNone(st.pop())

        st.push({"id": "CF1001"})
        st.push({"id": "CF1002"})
        self.assertEqual(st.peek()["id"], "CF1002")
        self.assertEqual(st.pop()["id"], "CF1002")
        self.assertEqual(st.pop()["id"], "CF1001")
        self.assertTrue(st.is_empty())

    def test_f7_performance_benchmarks(self):
        report = run_performance_benchmarks(sizes=(50, 100, 500))
        self.assertEqual(len(report["search_comparison"]), 3)
        self.assertEqual(len(report["sort_by_name"]), 3)
        self.assertEqual(len(report["sort_by_date"]), 3)
        for row in report["sort_by_name"]:
            self.assertTrue(row["outputs_match"])

    def test_engine_end_to_end_undo_and_claim(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = os.path.join(tmpdir, "test_cf.db")
            engine = CampusFindEngine(db_path=db_path)

            initial_count = engine.items_list.size()
            self.assertEqual(initial_count, 60)

            # Delete & restore via LIFO Undo Stack
            deleted = engine.delete_item("CF1001")
            self.assertIsNotNone(deleted)
            self.assertEqual(engine.items_list.size(), 59)
            self.assertIsNone(engine.id_table.get("CF1001"))

            restored = engine.undo_last_delete()
            self.assertEqual(restored["id"], "CF1001")
            self.assertEqual(engine.items_list.size(), 60)
            self.assertIsNotNone(engine.id_table.get("CF1001"))

            # Approve front claim (seeded CF1002) -> marks CF1002 as recovered
            processed, err = engine.process_front_claim("approved", "Verified in test")
            self.assertIsNone(err)
            self.assertEqual(processed["item_id"], "CF1002")
            self.assertEqual(engine.id_table.get("CF1002")["status"], "recovered")


if __name__ == "__main__":
    unittest.main()
