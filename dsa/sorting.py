"""
F3: Sorting algorithms implemented from scratch.
- Bubble Sort
- Insertion Sort
Supports sorting by item name or date (ascending or descending)
and counts comparisons, swaps/shifts, and execution time.
"""

import time
from datetime import datetime
from dsa.hash_table import normalize_text


def _get_sort_key(item, field):
    """
    Return a comparable key value for sorting by 'name' or 'date'.
    For 'date', valid ISO dates (YYYY-MM-DD) return (False, parsed_date),
    while missing/invalid dates return (True, None) so they stay at the end.
    """
    if field == "date":
        raw = str(item.get("date", "") or "").strip()
        try:
            return (False, datetime.strptime(raw, "%Y-%m-%d").date())
        except (ValueError, TypeError):
            return (True, None)
    return (False, normalize_text(item.get("name", "")))


def _is_out_of_order(left_key, right_key, descending=False):
    """Return True if left_key should come after right_key."""
    left_missing, left_val = left_key
    right_missing, right_val = right_key

    # Always keep missing/invalid dates at the end in both asc and desc order
    if left_missing and right_missing:
        return False
    if left_missing:
        return True
    if right_missing:
        return False

    return left_val < right_val if descending else left_val > right_val


def bubble_sort(items, field="name", descending=False):
    """
    Sort a copy of items using Bubble Sort.
    Time Complexity: Best O(n) with early exit, Avg/Worst O(n^2).
    Space Complexity: O(1) in-place auxiliary; O(n) for non-mutating copy.
    """
    arr = [dict(item) for item in items]
    n = len(arr)
    comparisons = 0
    swaps = 0

    start_time = time.perf_counter()

    for i in range(n - 1):
        swapped = False
        for j in range(0, n - i - 1):
            key_left = _get_sort_key(arr[j], field)
            key_right = _get_sort_key(arr[j + 1], field)
            comparisons += 1

            if _is_out_of_order(key_left, key_right, descending=descending):
                arr[j], arr[j + 1] = arr[j + 1], arr[j]
                swaps += 1
                swapped = True

        # Early exit if the list is already sorted
        if not swapped:
            break

    elapsed_ms = (time.perf_counter() - start_time) * 1000.0

    return {
        "algorithm": "Bubble Sort",
        "field": field,
        "order": "descending" if descending else "ascending",
        "results": arr,
        "input_size": n,
        "comparisons": comparisons,
        "moves": swaps,
        "move_label": "Swaps",
        "time_ms": round(elapsed_ms, 4),
        "time_complexity": "O(n^2) avg/worst, O(n) best",
        "space_complexity": "O(1) aux / O(n) copy",
    }


def insertion_sort(items, field="name", descending=False):
    """
    Sort a copy of items using Insertion Sort.
    Time Complexity: Best O(n), Avg/Worst O(n^2).
    Space Complexity: O(1) in-place auxiliary; O(n) for non-mutating copy.
    """
    arr = [dict(item) for item in items]
    n = len(arr)
    comparisons = 0
    shifts = 0

    start_time = time.perf_counter()

    for i in range(1, n):
        current_item = arr[i]
        current_key = _get_sort_key(current_item, field)
        j = i - 1

        while j >= 0:
            compare_key = _get_sort_key(arr[j], field)
            comparisons += 1

            if _is_out_of_order(compare_key, current_key, descending=descending):
                arr[j + 1] = arr[j]
                shifts += 1
                j -= 1
            else:
                break

        arr[j + 1] = current_item

    elapsed_ms = (time.perf_counter() - start_time) * 1000.0

    return {
        "algorithm": "Insertion Sort",
        "field": field,
        "order": "descending" if descending else "ascending",
        "results": arr,
        "input_size": n,
        "comparisons": comparisons,
        "moves": shifts,
        "move_label": "Shifts",
        "time_ms": round(elapsed_ms, 4),
        "time_complexity": "O(n^2) avg/worst, O(n) best",
        "space_complexity": "O(1) aux / O(n) copy",
    }


def compare_sorts(items, field="name", descending=False):
    """Run Bubble Sort and Insertion Sort on the exact same input and compare."""
    bubble_res = bubble_sort(items, field=field, descending=descending)
    insertion_res = insertion_sort(items, field=field, descending=descending)

    # Verify sorted order keys match identically
    bubble_keys = [_get_sort_key(item, field) for item in bubble_res["results"]]
    insertion_keys = [_get_sort_key(item, field) for item in insertion_res["results"]]
    outputs_match = bubble_keys == insertion_keys

    return {
        "field": field,
        "order": "descending" if descending else "ascending",
        "input_size": len(items),
        "outputs_match": outputs_match,
        "results": insertion_res["results"],
        "bubble_sort": {
            "algorithm": bubble_res["algorithm"],
            "comparisons": bubble_res["comparisons"],
            "moves": bubble_res["moves"],
            "move_label": bubble_res["move_label"],
            "time_ms": bubble_res["time_ms"],
            "time_complexity": bubble_res["time_complexity"],
            "space_complexity": bubble_res["space_complexity"],
        },
        "insertion_sort": {
            "algorithm": insertion_res["algorithm"],
            "comparisons": insertion_res["comparisons"],
            "moves": insertion_res["moves"],
            "move_label": insertion_res["move_label"],
            "time_ms": insertion_res["time_ms"],
            "time_complexity": insertion_res["time_complexity"],
            "space_complexity": insertion_res["space_complexity"],
        },
    }
