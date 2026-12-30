"""
Comprehensive CampusFind Audit Test Suite (Phases 4-14).
Tests all DSA edge cases, database persistence, security/input validation,
and end-to-end Workflows A-E using an isolated temporary SQLite database.

Run with:
    python -m unittest discover -s tests -v
"""

import os
import tempfile
import unittest
from datetime import date

import app as flask_app
from database import CampusFindEngine, get_connection
from dsa.linked_list import ItemLinkedList
from dsa.hash_table import HashTable, normalize_text
from dsa.search import linear_search, hash_lookup_by_id, hash_lookup_by_name
from dsa.sorting import bubble_sort, insertion_sort, compare_sorts
from dsa.matching import find_matches_for_lost_item
from dsa.queue_ds import ClaimQueue
from dsa.stack_ds import UndoStack
from dsa.performance import run_performance_benchmarks


class TestLinkedListFull(unittest.TestCase):
    def test_insert_traverse_update_delete_edges(self):
        ll = ItemLinkedList()
        # Delete from empty list
        self.assertIsNone(ll.delete("CF1"))
        self.assertEqual(ll.to_list(), [])

        # Insert first node and delete it (head == tail)
        ll.insert_end({"id": "CF1", "name": "A"})
        self.assertEqual(ll.size(), 1)
        self.assertEqual(ll.delete("CF1")["id"], "CF1")
        self.assertTrue(ll.is_empty())
        self.assertIsNone(ll.head)
        self.assertIsNone(ll.tail)

        # Insert 3 nodes: delete middle, delete head, delete tail
        ll.insert_end({"id": "CF1", "name": "First"})
        ll.insert_end({"id": "CF2", "name": "Middle"})
        ll.insert_end({"id": "CF3", "name": "Last"})
        self.assertEqual(ll.size(), 3)
        self.assertEqual(ll.find_by_id("CF2")["name"], "Middle")
        self.assertEqual(ll.update("CF2", {"name": "Updated Middle"})["name"], "Updated Middle")

        self.assertEqual(ll.delete("CF2")["id"], "CF2")
        self.assertEqual([x["id"] for x in ll.to_list()], ["CF1", "CF3"])
        self.assertEqual(ll.delete("CF1")["id"], "CF1")
        self.assertEqual(ll.head.data["id"], "CF3")
        self.assertEqual(ll.delete("CF3")["id"], "CF3")
        self.assertTrue(ll.is_empty())


class TestHashTableFull(unittest.TestCase):
    def test_collision_chaining_update_delete_and_list_helpers(self):
        ht = HashTable(capacity=2)
        ht.put("K1", "v1")
        ht.put("K2", "v2")
        ht.put("K3", "v3")
        self.assertEqual(ht.size(), 3)
        self.assertGreaterEqual(ht.stats()["total_collisions"], 1)

        # Update existing key
        ht.put("K2", "v2-updated")
        self.assertEqual(ht.get("K2"), "v2-updated")
        self.assertEqual(ht.size(), 3)

        # Delete & missing key
        self.assertTrue(ht.delete("K2"))
        self.assertFalse(ht.delete("MISSING"))
        self.assertIsNone(ht.get("K2"))
        self.assertEqual(ht.size(), 2)

        # Multi-value list helper (duplicate names/categories)
        multi = HashTable(capacity=5)
        multi.append_to_list_value("bottle", {"id": "CF1", "name": "Bottle"})
        multi.append_to_list_value("bottle", {"id": "CF2", "name": "Bottle"})
        self.assertEqual(len(multi.get("bottle")), 2)
        self.assertTrue(multi.remove_from_list_value("bottle", "CF1"))
        self.assertEqual([x["id"] for x in multi.get("bottle")], ["CF2"])
        self.assertFalse(multi.remove_from_list_value("bottle", "CF999"))
        self.assertTrue(multi.remove_from_list_value("bottle", "CF2"))
        self.assertIsNone(multi.get("bottle"))


class TestSearchAndSortFull(unittest.TestCase):
    def test_linear_search_all_cases(self):
        items = [
            {"id": "1", "name": "Black Water Bottle", "category": "Bottle"},
            {"id": "2", "name": "black water bottle", "category": "Bottle"},
            {"id": "3", "name": "Casio Calculator", "category": "Electronics"},
        ]
        # Exact, partial, case-insensitive, duplicate, category, missing, empty
        self.assertEqual(linear_search(items, name_query="BLACK WATER BOTTLE")["count"], 2)
        self.assertEqual(linear_search(items, name_query="calc")["count"], 1)
        self.assertEqual(linear_search(items, category_query="electronics")["count"], 1)
        self.assertEqual(linear_search(items, name_query="violin")["count"], 0)
        self.assertEqual(linear_search(items, name_query="", category_query="")["count"], 3)

    def test_sort_edges_and_invalid_dates(self):
        # Empty and single record
        self.assertEqual(bubble_sort([], field="name")["results"], [])
        self.assertEqual(insertion_sort([], field="date")["results"], [])
        single = [{"id": "1", "name": "Only", "date": "2026-12-01"}]
        self.assertEqual(bubble_sort(single, field="name")["results"][0]["id"], "1")
        self.assertEqual(insertion_sort(single, field="date")["results"][0]["id"], "1")

        # Invalid/missing dates stay at the end in both asc and desc order
        mixed = [
            {"id": "A", "name": "Zebra", "date": "2026-12-10"},
            {"id": "B", "name": "alpha", "date": "invalid-date"},
            {"id": "C", "name": "Alpha", "date": "2026-12-01"},
            {"id": "D", "name": "Beta", "date": ""},
            {"id": "E", "name": "Gamma", "date": "2026-12-10"},
        ]
        original_ids = [x["id"] for x in mixed]

        asc_date = insertion_sort(mixed, field="date", descending=False)["results"]
        self.assertEqual([x["id"] for x in asc_date[:3]], ["C", "A", "E"])
        self.assertEqual({x["id"] for x in asc_date[3:]}, {"B", "D"})

        desc_date = insertion_sort(mixed, field="date", descending=True)["results"]
        self.assertEqual([x["id"] for x in desc_date[:3]], ["A", "E", "C"])
        self.assertEqual({x["id"] for x in desc_date[3:]}, {"B", "D"})

        cmp_res = compare_sorts(mixed, field="name", descending=False)
        self.assertTrue(cmp_res["outputs_match"])

        # Original list must NOT be mutated
        self.assertEqual([x["id"] for x in mixed], original_ids)


class TestMatchingFull(unittest.TestCase):
    def test_matching_rules_and_recovered_exclusion(self):
        cat_table = HashTable(capacity=11)
        found_items = [
            {"id": "F1", "name": "Black Wallet", "category": "Accessories", "location": "Library", "date": "2026-12-02", "report_type": "found", "status": "active"},
            {"id": "F2", "name": "Leather Wallet", "category": "Accessories", "location": "Library", "date": "2026-12-03", "report_type": "found", "status": "active"},
            {"id": "F3", "name": "Sunglasses", "category": "Accessories", "location": "Hostel", "date": "2026-12-25", "report_type": "found", "status": "active"},
            {"id": "F4", "name": "Black Wallet", "category": "Accessories", "location": "Library", "date": "2026-12-01", "report_type": "found", "status": "recovered"},
            {"id": "F5", "name": "Black Wallet", "category": "Bags", "location": "Library", "date": "2026-12-02", "report_type": "found", "status": "active"},
        ]
        for item in found_items:
            if item["report_type"] == "found" and item["status"] == "active":
                cat_table.append_to_list_value(normalize_text(item["category"]), item)

        lost = {"id": "L1", "name": "Black Wallet", "category": "Accessories", "location": "Library", "date": "2026-12-01", "report_type": "lost", "status": "active"}
        matches = find_matches_for_lost_item(lost, cat_table)
        matched_ids = [m["found_item"]["id"] for m in matches]

        # Exact match first, similar second; unrelated, recovered, and different category excluded
        self.assertEqual(matched_ids, ["F1", "F2"])
        self.assertIn("Exact same item name", matches[0]["reasons"])
        self.assertNotIn("F4", matched_ids)
        self.assertNotIn("F5", matched_ids)

        # Same-date wording check
        same_day_lost = {"id": "L2", "name": "Black Wallet", "category": "Accessories", "location": "Library", "date": "2026-12-02", "report_type": "lost", "status": "active"}
        same_day_matches = find_matches_for_lost_item(same_day_lost, cat_table)
        self.assertIn("Found on the same date", same_day_matches[0]["reasons"])


class TestAPIWorkflowsSecurityAndPersistence(unittest.TestCase):
    def setUp(self):
        self.tmpdir = tempfile.TemporaryDirectory()
        self.db_path = os.path.join(self.tmpdir.name, "audit.db")
        self.original_engine = flask_app.engine
        self.engine = CampusFindEngine(db_path=self.db_path)
        flask_app.engine = self.engine
        flask_app.app.config["TESTING"] = True
        self.client = flask_app.app.test_client()

    def tearDown(self):
        flask_app.engine = self.original_engine
        self.tmpdir.cleanup()

    def test_routes_and_security_validation(self):
        # Homepage loads
        self.assertEqual(self.client.get("/").status_code, 200)
        self.assertEqual(self.client.get("/api/dashboard").status_code, 200)

        # Invalid date rejected (including non-zero-padded date)
        bad_date = self.client.post("/api/items", json={
            "name": "Test Item",
            "category": "Other",
            "location": "Library",
            "date": "2026-99-99",
            "report_type": "lost",
        })
        self.assertEqual(bad_date.status_code, 400)
        unpadded_date = self.client.post("/api/items", json={
            "name": "Test Item",
            "category": "Other",
            "location": "Library",
            "date": "2026-1-5",
            "report_type": "lost",
        })
        self.assertEqual(unpadded_date.status_code, 400)

        # Non-object JSON payloads return 400 instead of 500
        self.assertEqual(self.client.post("/api/items", json=["bad"]).status_code, 400)
        self.assertEqual(self.client.put("/api/items/CF1001", json=["bad"]).status_code, 400)
        self.assertEqual(self.client.delete("/api/items/CF1001", json=["bad"]).status_code, 400)
        self.assertEqual(self.client.post("/api/claims", json=["bad"]).status_code, 400)
        self.assertEqual(self.client.post("/api/claims/process", json=["bad"]).status_code, 400)

        # Invalid field types rejected (400) and JSON null description becomes ""
        bad_type = self.client.post("/api/items", json={
            "name": ["bad"],
            "category": "Other",
            "location": "Library",
            "date": "2026-12-26",
            "report_type": "lost",
        })
        self.assertEqual(bad_type.status_code, 400)
        null_desc = self.client.post("/api/items", json={
            "name": "Null Desc Test",
            "category": "Other",
            "description": None,
            "location": "Library",
            "date": "2026-12-26",
            "report_type": "lost",
        })
        self.assertEqual(null_desc.status_code, 201)
        self.assertEqual(null_desc.get_json()["item"]["description"], "")

        # Empty update rejected
        bad_update = self.client.put("/api/items/CF1001", json={"name": "   "})
        self.assertEqual(bad_update.status_code, 400)

        # Duplicate exact submission rejected (409)
        dup_res = self.client.post("/api/items", json={
            "name": "Black Water Bottle",
            "category": "Bottle",
            "description": "Matte black Milton steel bottle with blue cap",
            "location": "Central Library",
            "date": "2026-12-01",
            "report_type": "lost",
        })
        self.assertEqual(dup_res.status_code, 409)

        # Invalid hash lookup mode rejected
        self.assertEqual(self.client.get("/api/search/hash?by=invalid&q=CF1001").status_code, 400)

        # Unauthorized claim approval rejected (403), including empty PIN
        unauth_claim = self.client.post("/api/claims/process", json={
            "reviewer_pin": "wrong",
            "decision": "approved",
        })
        self.assertEqual(unauth_claim.status_code, 403)
        empty_pin_claim = self.client.post("/api/claims/process", json={
            "reviewer_pin": "   ",
            "decision": "approved",
        })
        self.assertEqual(empty_pin_claim.status_code, 403)

        # Unauthorized delete rejected (403)
        unauth_del = self.client.delete("/api/items/CF1001")
        self.assertEqual(unauth_del.status_code, 403)

        # Invalid claim submissions rejected (lost item & recovered item)
        self.assertEqual(self.client.post("/api/claims", json={
            "item_id": "CF1001",
            "claimant_name": "Tester",
            "contact_info": "t@example.edu",
            "proof_description": "Claim on lost item",
        }).status_code, 400)
        self.assertEqual(self.client.post("/api/claims", json={
            "item_id": "CF1023",
            "claimant_name": "Tester",
            "contact_info": "t@example.edu",
            "proof_description": "Claim on recovered item",
        }).status_code, 400)

        # SQL injection-like input safely treated as literal string
        sqli_res = self.client.get("/api/search/linear?name=' OR 1=1 --")
        self.assertEqual(sqli_res.status_code, 200)
        self.assertEqual(sqli_res.get_json()["count"], 0)

        # XSS payload stored safely as plain text (escaped client-side by escapeHtml)
        xss_post = self.client.post("/api/items", json={
            "name": "<script>alert(1)</script> Watch",
            "category": "Accessories",
            "location": "Library",
            "date": "2026-12-26",
            "report_type": "lost",
        })
        self.assertEqual(xss_post.status_code, 201)

    def test_workflows_a_through_e_and_persistence(self):
        # Workflow B: Report found item -> Workflow A: Report matching lost item -> verify match
        found_resp = self.client.post("/api/items", json={
            "name": "Green Scientific Bottle",
            "category": "Bottle",
            "location": "Seminar Hall",
            "date": "2026-12-27",
            "description": "Audit test found bottle",
            "report_type": "found",
        })
        self.assertEqual(found_resp.status_code, 201)
        found_id = found_resp.get_json()["item"]["id"]

        lost_resp = self.client.post("/api/items", json={
            "name": "Green Scientific Bottle",
            "category": "Bottle",
            "location": "Seminar Hall",
            "date": "2026-12-26",
            "description": "Audit test lost bottle",
            "report_type": "lost",
        })
        self.assertEqual(lost_resp.status_code, 201)
        lost_suggestions = lost_resp.get_json()["suggestions"]
        self.assertTrue(any(s["found_item"]["id"] == found_id for s in lost_suggestions))

        # Workflow C: Submit claim -> duplicate rejected (409) -> second claimant allowed (FIFO)
        c1 = self.client.post("/api/claims", json={
            "item_id": found_id,
            "claimant_name": "Audit Tester",
            "contact_info": "audit@example.edu",
            "proof_description": "Unique green sticker on bottom",
        })
        self.assertEqual(c1.status_code, 201)

        c1_dup = self.client.post("/api/claims", json={
            "item_id": found_id,
            "claimant_name": "audit tester",
            "contact_info": "AUDIT@example.edu",
            "proof_description": "unique green sticker on bottom",
        })
        self.assertEqual(c1_dup.status_code, 409)

        c2_other = self.client.post("/api/claims", json={
            "item_id": found_id,
            "claimant_name": "Second Claimant",
            "contact_info": "second@example.edu",
            "proof_description": "Another proof description for same item",
        })
        self.assertEqual(c2_other.status_code, 201)

        # Verify approving seeded front claim CF1002 marks it recovered
        approve_res = self.client.post("/api/claims/process", json={
            "reviewer_pin": "1234",
            "decision": "approved",
            "reviewer_note": "Audit verified",
        })
        self.assertEqual(approve_res.status_code, 200)
        self.assertEqual(approve_res.get_json()["claim"]["item_id"], "CF1002")
        self.assertEqual(self.engine.id_table.get("CF1002")["status"], "recovered")

        # Reject next claim (CF1009) -> must remain active
        reject_res = self.client.post("/api/claims/process", json={
            "reviewer_pin": "1234",
            "decision": "rejected",
            "reviewer_note": "Insufficient proof",
        })
        self.assertEqual(reject_res.status_code, 200)
        self.assertEqual(self.engine.id_table.get("CF1009")["status"], "active")

        # Cannot approve a pending claim if target item was edited from found -> lost
        self.client.put("/api/items/CF1014", json={"report_type": "lost"})
        blocked_approve = self.client.post("/api/claims/process", json={
            "reviewer_pin": "1234",
            "decision": "approved",
        })
        self.assertEqual(blocked_approve.status_code, 400)
        self.client.put("/api/items/CF1014", json={"report_type": "found"})

        # Workflow D: Delete two items -> Undo twice (LIFO) -> Search restored item
        del1 = self.client.delete("/api/items/CF1001", headers={"X-Reviewer-Pin": "1234"})
        del2 = self.client.delete("/api/items/CF1003", headers={"X-Reviewer-Pin": "1234"})
        self.assertEqual(del1.status_code, 200)
        self.assertEqual(del2.status_code, 200)

        undo1 = self.client.post("/api/undo")
        self.assertEqual(undo1.get_json()["restored_item"]["id"], "CF1003")
        undo2 = self.client.post("/api/undo")
        self.assertEqual(undo2.get_json()["restored_item"]["id"], "CF1001")

        # Empty stack returns 400
        self.assertEqual(self.client.post("/api/undo").status_code, 400)

        # Restored item is searchable again in hash table
        lookup = self.client.get("/api/search/hash?by=id&q=CF1001").get_json()
        self.assertTrue(lookup["found"])

        # Workflow E: Sort compare endpoint
        sort_res = self.client.get("/api/sort?algorithm=compare&field=name&order=asc")
        self.assertEqual(sort_res.status_code, 200)
        self.assertTrue(sort_res.get_json()["outputs_match"])

        # Persistence across simulated restart
        restarted_engine = CampusFindEngine(db_path=self.db_path)
        self.assertEqual(restarted_engine.id_table.get("CF1002")["status"], "recovered")
        self.assertEqual(restarted_engine.id_table.get("CF1009")["status"], "active")
        self.assertIsNotNone(restarted_engine.id_table.get(found_id))
        self.assertEqual(restarted_engine.undo_stack.size(), 0)

        # Database table check
        conn = get_connection(self.db_path)
        tables = {r[0] for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'").fetchall()}
        conn.close()
        self.assertTrue({"items", "deleted_items", "claims"}.issubset(tables))

    def test_performance_api_real_timings(self):
        res = self.client.get("/api/performance")
        self.assertEqual(res.status_code, 200)
        data = res.get_json()
        self.assertEqual(data["sizes"], [50, 100, 500])
        self.assertEqual(len(data["search_comparison"]), 3)
        print("\n--- Actual Performance Benchmark Results ---")
        for row in data["search_comparison"]:
            print(f"Search n={row['size']}: Linear comps={row['linear_comparisons']} ({row['linear_time_ms']} ms), "
                  f"Hash probes={row['hash_comparisons']} ({row['hash_time_ms']} ms), collisions={row['hash_collisions']}")
        for row in data["sort_by_name"]:
            print(f"Sort(name) n={row['size']}: Bubble comps={row['bubble_comparisons']} swaps={row['bubble_swaps']} ({row['bubble_time_ms']} ms), "
                  f"Insertion comps={row['insertion_comparisons']} shifts={row['insertion_shifts']} ({row['insertion_time_ms']} ms), match={row['outputs_match']}")
        for row in data["sort_by_date"]:
            print(f"Sort(date) n={row['size']}: Bubble comps={row['bubble_comparisons']} swaps={row['bubble_swaps']} ({row['bubble_time_ms']} ms), "
                  f"Insertion comps={row['insertion_comparisons']} shifts={row['insertion_shifts']} ({row['insertion_time_ms']} ms), match={row['outputs_match']}")


if __name__ == "__main__":
    unittest.main()
