"""
F7: Performance comparison module.
Generates synthetic datasets of sizes 50, 100, and 500 records and compares:
- Linear Search vs Hash Table exact lookup (by Item ID)
- Bubble Sort vs Insertion Sort (by Item Name and by Date)
"""

import random
import time
from datetime import date, timedelta
from dsa.hash_table import HashTable
from dsa.search import linear_search, hash_lookup_by_id
from dsa.sorting import compare_sorts


SAMPLE_NAMES = [
    "Black Water Bottle", "Student ID Card", "Casio Calculator",
    "Blue Umbrella", "USB Flash Drive", "Wireless Earbuds",
    "Physics Textbook", "Notebook Spiral", "Hostel Room Key",
    "Silver Wrist Watch", "Black Wallet", "Laptop Charger",
    "ID Card Lanyard", "Scientific Calculator", "Spectacles Case",
    "Denim Jacket", "Power Bank", "Steel Lunch Box",
    "Bike Keychain", "Canvas Backpack",
]

SAMPLE_CATEGORIES = [
    "Electronics", "ID Card", "Books", "Keys", "Bottle", "Accessories", "Bags", "Other"
]

SAMPLE_LOCATIONS = [
    "Central Library", "Main Canteen", "Academic Block A", "Academic Block B",
    "Computer Lab 1", "Computer Lab 2", "Auditorium", "Sports Complex",
    "Parking Lot", "Seminar Hall",
]


def generate_synthetic_dataset(size, seed=42):
    """Create a deterministic list of synthetic item records for benchmarking."""
    rng = random.Random(seed + size)
    base_date = date(2026, 9, 1)
    records = []

    for i in range(1, size + 1):
        name = rng.choice(SAMPLE_NAMES)
        category = rng.choice(SAMPLE_CATEGORIES)
        location = rng.choice(SAMPLE_LOCATIONS)
        item_date = (base_date + timedelta(days=rng.randint(0, 110))).isoformat()
        report_type = "lost" if i % 2 == 1 else "found"
        records.append({
            "id": f"BM{i:04d}",
            "name": name,
            "category": category,
            "description": f"Synthetic test record #{i}",
            "location": location,
            "date": item_date,
            "report_type": report_type,
            "status": "active",
        })
    return records


def run_performance_benchmarks(sizes=(50, 100, 500)):
    """Run search and sort benchmarks for each sample size."""
    search_rows = []
    sort_name_rows = []
    sort_date_rows = []

    for n in sizes:
        dataset = generate_synthetic_dataset(n)

        # Build a custom hash table sized proportionally to keep load factor reasonable
        table_capacity = max(31, n * 2 + 1)
        id_table = HashTable(capacity=table_capacity)
        for item in dataset:
            id_table.put(item["id"], item)

        # Search for an item near the end (shows Linear Search worst-case tendency vs O(1) hash)
        target_item = dataset[n - 1]
        target_id = target_item["id"]

        # Measure Linear Search by exact ID scan for fair apples-to-apples comparison
        t0 = time.perf_counter()
        lin_comps = 0
        lin_found = False
        for item in dataset:
            lin_comps += 1
            if item["id"] == target_id:
                lin_found = True
                break
        lin_ms = round((time.perf_counter() - t0) * 1000.0, 4)

        hash_res = hash_lookup_by_id(id_table, target_id)

        # Also measure Linear Search by name for missing key (worst-case unsuccessful search)
        unsuccessful_search = linear_search(dataset, name_query="NonExistentItemXYZ")

        search_rows.append({
            "size": n,
            "target_id": target_id,
            "linear_found": lin_found,
            "linear_comparisons": lin_comps,
            "linear_time_ms": lin_ms,
            "linear_unsuccessful_comparisons": unsuccessful_search["comparisons"],
            "linear_unsuccessful_time_ms": unsuccessful_search["time_ms"],
            "hash_found": hash_res["found"],
            "hash_comparisons": hash_res["comparisons"],
            "hash_time_ms": hash_res["time_ms"],
            "hash_bucket": hash_res["bucket_index"],
            "hash_collisions": id_table.stats()["total_collisions"],
        })

        # Sort by Name comparison
        cmp_name = compare_sorts(dataset, field="name", descending=False)
        sort_name_rows.append({
            "size": n,
            "outputs_match": cmp_name["outputs_match"],
            "bubble_comparisons": cmp_name["bubble_sort"]["comparisons"],
            "bubble_swaps": cmp_name["bubble_sort"]["moves"],
            "bubble_time_ms": cmp_name["bubble_sort"]["time_ms"],
            "insertion_comparisons": cmp_name["insertion_sort"]["comparisons"],
            "insertion_shifts": cmp_name["insertion_sort"]["moves"],
            "insertion_time_ms": cmp_name["insertion_sort"]["time_ms"],
        })

        # Sort by Date comparison
        cmp_date = compare_sorts(dataset, field="date", descending=False)
        sort_date_rows.append({
            "size": n,
            "outputs_match": cmp_date["outputs_match"],
            "bubble_comparisons": cmp_date["bubble_sort"]["comparisons"],
            "bubble_swaps": cmp_date["bubble_sort"]["moves"],
            "bubble_time_ms": cmp_date["bubble_sort"]["time_ms"],
            "insertion_comparisons": cmp_date["insertion_sort"]["comparisons"],
            "insertion_shifts": cmp_date["insertion_sort"]["moves"],
            "insertion_time_ms": cmp_date["insertion_sort"]["time_ms"],
        })

    complexity_summary = [
        {
            "module": "F1: Singly Linked List",
            "operation": "Insert (tail) / Search / Update / Delete",
            "best": "O(1) insert / O(1) head",
            "average": "O(n) search/update/delete",
            "worst": "O(n)",
            "space": "O(n)",
        },
        {
            "module": "F2: Linear Search",
            "operation": "Search by name or category",
            "best": "O(1) (single-target early exit; O(n) multi-match)",
            "average": "O(n)",
            "worst": "O(n)",
            "space": "O(1) aux / O(k) results",
        },
        {
            "module": "F2: Hash Table (Chaining)",
            "operation": "Exact lookup by ID or normalized name",
            "best": "O(1)",
            "average": "O(1)",
            "worst": "O(n) (all keys collide)",
            "space": "O(n)",
        },
        {
            "module": "F3: Bubble Sort",
            "operation": "Sort by name or date",
            "best": "O(n) (already sorted)",
            "average": "O(n^2)",
            "worst": "O(n^2)",
            "space": "O(1) aux / O(n) copy",
        },
        {
            "module": "F3: Insertion Sort",
            "operation": "Sort by name or date",
            "best": "O(n) (already sorted)",
            "average": "O(n^2)",
            "worst": "O(n^2)",
            "space": "O(1) aux / O(n) copy",
        },
        {
            "module": "F4: Category Hash Table Matching",
            "operation": "Fetch found candidates & apply rules",
            "best": "O(1) lookup",
            "average": "O(1 + c) (c = items in category)",
            "worst": "O(n)",
            "space": "O(n)",
        },
        {
            "module": "F5: Linked Queue (FIFO)",
            "operation": "Enqueue claim / Dequeue front claim",
            "best": "O(1)",
            "average": "O(1)",
            "worst": "O(1)",
            "space": "O(n)",
        },
        {
            "module": "F6: Linked Stack (LIFO)",
            "operation": "Push deleted item / Pop to undo",
            "best": "O(1)",
            "average": "O(1)",
            "worst": "O(1)",
            "space": "O(n)",
        },
    ]

    return {
        "sizes": list(sizes),
        "search_comparison": search_rows,
        "sort_by_name": sort_name_rows,
        "sort_by_date": sort_date_rows,
        "complexity_summary": complexity_summary,
    }
