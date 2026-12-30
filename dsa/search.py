"""
F2: Searching algorithms.
- Linear Search by item name and/or category.
- Hash Table exact lookup by Item ID or normalized item name.
"""

import time
from dsa.hash_table import normalize_text


def linear_search(items, name_query="", category_query=""):
    """
    Search items sequentially by name (partial match) and/or category (exact match).
    Returns a dictionary containing matching records, comparison count, and runtime in ms.
    Time Complexity: O(n), Space Complexity: O(k) for k matches.
    """
    norm_name = normalize_text(name_query)
    norm_cat = normalize_text(category_query)

    start_time = time.perf_counter()
    results = []
    comparisons = 0

    for item in items:
        item_name = normalize_text(item.get("name", ""))
        item_cat = normalize_text(item.get("category", ""))
        matched = True

        if norm_name:
            comparisons += 1
            if norm_name not in item_name:
                matched = False

        if matched and norm_cat:
            comparisons += 1
            if item_cat != norm_cat:
                matched = False

        if not norm_name and not norm_cat:
            comparisons += 1

        if matched:
            results.append(dict(item))

    elapsed_ms = (time.perf_counter() - start_time) * 1000.0

    return {
        "algorithm": "Linear Search",
        "results": results,
        "count": len(results),
        "input_size": len(items),
        "comparisons": comparisons,
        "time_ms": round(elapsed_ms, 4),
        "time_complexity": "O(n)",
        "space_complexity": "O(1) aux / O(k) results",
    }


def hash_lookup_by_id(id_table, item_id):
    """
    Exact lookup by Item ID using the custom Hash Table.
    Handles missing keys and reports collision/probe details.
    """
    key = str(item_id).strip().upper()
    start_time = time.perf_counter()
    info = id_table.get_with_metrics(key)
    elapsed_ms = (time.perf_counter() - start_time) * 1000.0

    results = [dict(info["value"])] if info["found"] else []
    return {
        "algorithm": "Hash Table Lookup (ID)",
        "query": key,
        "found": info["found"],
        "results": results,
        "count": len(results),
        "bucket_index": info["bucket_index"],
        "bucket_length": info["bucket_length"],
        "collision_in_bucket": info["collision_in_bucket"],
        "comparisons": info["comparisons"],
        "time_ms": round(elapsed_ms, 4),
        "time_complexity": "O(1) avg / O(n) worst",
        "space_complexity": "O(n)",
    }


def hash_lookup_by_name(name_table, item_name):
    """
    Exact lookup by normalized item name using the custom Hash Table.
    Supports duplicate item names because each key stores a list of matching items.
    """
    norm_name = normalize_text(item_name)
    start_time = time.perf_counter()
    info = name_table.get_with_metrics(norm_name)
    elapsed_ms = (time.perf_counter() - start_time) * 1000.0

    results = [dict(entry) for entry in info["value"]] if info["found"] else []
    return {
        "algorithm": "Hash Table Lookup (Normalized Name)",
        "query": norm_name,
        "found": info["found"],
        "results": results,
        "count": len(results),
        "bucket_index": info["bucket_index"],
        "bucket_length": info["bucket_length"],
        "collision_in_bucket": info["collision_in_bucket"],
        "comparisons": info["comparisons"],
        "time_ms": round(elapsed_ms, 4),
        "time_complexity": "O(1) avg / O(n) worst",
        "space_complexity": "O(n)",
    }
