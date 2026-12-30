# CampusFind — Complete Audit & Test Report

**Project:** CampusFind — Campus Lost & Found Management System  
**Course:** B.Tech V Semester DSA Mini-Project — Chanakya University, Bangalore  
**Audit Date:** 2026-12-30  

> **Execution Summary:**  
> - **Automated test suite (`python -m unittest discover -s tests -v`):** **17 / 17 PASS** in `5.023s` (executed locally by the project owner after all bug fixes were applied).  
> - **Flask startup (`python app.py`):** Started cleanly on `http://127.0.0.1:5000` (`Debug mode: off`, no startup errors).  
> - **Live browser UI inspection:** **`NOT TESTED`** by the agent because the `chrome_devtools` MCP browser server is not connected in this session. Please perform the quick manual browser click-through checklist in Section 9 before submission.  
> - No test results, timings, or deployment statuses have been fabricated.

---

## 1. Project Inspection Summary

All project files were inspected line-by-line:
- **Backend & DB:** `app.py`, `database.py`, `seed_data.py`
- **DSA package (implemented manually from scratch):** `dsa/__init__.py`, `dsa/linked_list.py`, `dsa/hash_table.py`, `dsa/search.py`, `dsa/sorting.py`, `dsa/matching.py`, `dsa/queue_ds.py`, `dsa/stack_ds.py`, `dsa/performance.py`
- **Frontend:** `templates/index.html`, `static/style.css`, `static/script.js`
- **Tests:** `tests/test_dsa.py`, `tests/test_audit.py`
- **Config & docs:** `requirements.txt`, `render.yaml`, `.gitignore`, `README.md`, `FINAL_TEST_REPORT.md`
- **Database file:** `campusfind.db` (36,864 bytes SQLite database)

### DSA Implementation Integrity (Verified)
- **Linked List (`dsa/linked_list.py`):** Manual `Node` + `ItemLinkedList` (`head`, `tail`, `_count`). Covers empty delete, head/single-node/middle/tail delete, insert, find, update, traversal.
- **Hash Table (`dsa/hash_table.py`):** Manual polynomial rolling hash + separate chaining (`self.buckets` list of `[key, value]` chains). Does not substitute Python `dict`. Tracks probes, chain length, collisions, and load factor.
- **Search (`dsa/search.py`):** Manual sequential Linear Search (partial case-insensitive name + exact category) and custom Hash Table exact lookup by ID or normalized name (handles duplicate names).
- **Sorting (`dsa/sorting.py`):** Manual Bubble Sort (with early exit) and Insertion Sort; both stable, non-mutating (work on copies), and keep missing/invalid dates at the end in both ascending and descending orders.
- **Matching (`dsa/matching.py`):** Custom Category Hash Table (`category_table`) + rule-based scoring (category, name similarity, location similarity, date proximity) + manual bubble sort on candidate scores. Excludes recovered items.
- **Queue (`dsa/queue_ds.py`):** Manual linked FIFO `ClaimQueue` with O(1) `enqueue`, `dequeue`, `peek`. Resets `rear = None` on empty dequeue.
- **Stack (`dsa/stack_ds.py`):** Manual linked LIFO `UndoStack` with O(1) `push`, `pop`, `peek`.
- **Performance (`dsa/performance.py`):** Deterministic datasets of sizes `50`, `100`, `500`; measures real algorithm execution using `time.perf_counter()`.

---

## 2. All Pages & Sections

| Page / Section | Route / Hash | Static Code Check | Live Browser Check |
|---|---|---|---|
| Dashboard (Home) | `/` / `#home` | Verified (`GET /` returns 200 in tests) | NOT TESTED |
| Report Lost Item | `#report-lost` | Present, form + Reset (`defaultValue = today`) + auto match panel | NOT TESTED |
| Report Found Item | `#report-found` | Present, form + Reset (`defaultValue = today`) | NOT TESTED |
| View All Items | `#view-items` | Present, filters, sorting, compare, Edit, Claim, PIN-gated Delete | NOT TESTED |
| Search Items | `#search` | Present, Linear Search + Hash Table Lookup forms & metrics | NOT TESTED |
| Match Suggestions | `#matches` | Present, lost item dropdown + reasons table + disclaimer | NOT TESTED |
| Claims | `#claims` | Present, submit claim form + FIFO pending queue + history + PIN | NOT TESTED |
| Undo Delete | `#undo` | Present, LIFO stack table + Undo button | NOT TESTED |
| Performance Analysis | `#performance` | Present, benchmark trigger + 4 tables + observations | NOT TESTED |
| About Project | `#about` | Present, problem statement, DSA module table, tech stack note | NOT TESTED |

---

## 3. Bugs Discovered and Fixed (32 Total)

### Earlier Audit Pass (Fixes #1–#14)
| # | Severity | Issue | Fix Applied | File(s) |
|---|---|---|---|---|
| 1 | High | `DELETE /api/items/<id>` lacked Reviewer PIN check | Added `X-Reviewer-Pin` / JSON `reviewer_pin` check using `hmac.compare_digest` + UI PIN input | `app.py`, `templates/index.html`, `static/script.js` |
| 2 | Medium | Missing ISO date validation on `POST` / `PUT` items | Added `_is_valid_iso_date()` returning HTTP 400 | `app.py` |
| 3 | Medium | `PUT /api/items/<id>` allowed blank required fields | Added non-empty checks | `app.py` |
| 4 | Medium | `POST /api/items` allowed identical duplicate active items | Added exact duplicate check returning HTTP 409 | `app.py` |
| 5 | Medium | Missing max length checks on text inputs | Added server-side length limits (120 / 60 / 500 / 100 / 300) | `app.py` |
| 6 | Low | Invalid/missing dates sorted lexicographically | Updated `_get_sort_key()` and `_is_out_of_order()` to keep invalid dates last | `dsa/sorting.py` |
| 7 | Low | Missing **About Project** page | Added 10th sidebar link and `#section-about` | `templates/index.html`, `static/script.js` |
| 8 | Low | `api_search_hash` did not validate `by` parameter | Restricted strictly to `id` or `name` | `app.py` |
| 9 | Low | Non-constant-time PIN check | Switched to `hmac.compare_digest()` | `app.py` |
| 10 | Low | Edit panel stayed open if that item was deleted | Auto-hide `#edit-item-panel` on delete | `static/script.js` |
| 11 | Low | Space complexity labels lacked copy/result nuance | Clarified `O(1) aux / O(n) copy` and `O(1) aux / O(k) results` | `dsa/sorting.py`, `dsa/search.py`, `dsa/performance.py` |
| 12 | Low | `init_db()` lacked `try/finally` around `conn.close()` | Wrapped in `try/finally` | `database.py` |
| 13 | Low | Match Suggestions dropdown didn't show recovered status | Added `[recovered]` suffix | `static/script.js` |
| 14 | Low | No hint that blank Linear Search returns all items | Added short note under form | `templates/index.html` |

### Latest Audit Pass (Fixes #15–#32)
| # | Severity | Issue Found | Fix Applied | File(s) |
|---|---|---|---|---|
| 15 | High | Non-object JSON payloads (`[]`, `"text"`) crashed with `AttributeError` (HTTP 500) | Added `_get_json_dict()` returning HTTP 400 | `app.py` |
| 16 | High | JSON `null` fields turned into literal `"None"`, and list/dict/bool values could be coerced to strings | Added `_clean_str()` helper in `POST`/`PUT` item and claim routes | `app.py` |
| 17 | High | Empty `REVIEWER_PIN` env var (`""`) allowed blank PIN bypass | Defaulted empty env var back to `"1234"` and rejected blank PIN candidates | `app.py` |
| 18 | High | `undo_last_delete()` popped before DB commit and lacked duplicate-ID guard | Changed to `peek()`, check existing DB row, commit SQLite transaction, then `pop()` & sync | `database.py` |
| 19 | High | `delete_item()` mutated `items_list` before SQLite commit | Committed `DELETE` + `INSERT` in one transaction before updating memory structures | `database.py` |
| 20 | High | `process_front_claim()` allowed approving a claim after item changed `found` → `lost`, and split claim/item updates across two transactions | Added `report_type != "found"` guard and merged both SQLite updates into one transaction before dequeueing | `database.py` |
| 21 | Medium | `submit_claim()` allowed identical duplicate pending claims | Added duplicate pending claim guard returning HTTP 409 (while still allowing different claimants on same item) | `database.py`, `app.py` |
| 22 | Medium | `_is_valid_iso_date()` accepted non-zero-padded dates like `"2026-1-5"` | Verified `parsed.strftime("%Y-%m-%d") == date_str` | `app.py` |
| 23 | Medium | `database.py` methods lacked `try/finally` around `conn.close()` | Wrapped all SQLite operations in `try/finally: conn.close()` | `database.py` |
| 24 | Medium | `render.yaml` hardcoded `REVIEWER_PIN: "1234"` | Changed to `sync: false` with comment prompting private PIN setup on Render | `render.yaml` |
| 25 | Medium | Report Lost/Found Reset cleared dates to blank and left stale match results | Set `defaultValue = today` and hid `#lost-match-result` on `reset` | `static/script.js` |
| 26 | Low | Several `fetch` calls lacked `res.ok` checks | Added `if (!res.ok)` error handling across loaders/actions | `static/script.js` |
| 27 | Low | Browser Back/Forward didn't switch sections on hash change | Added `window.addEventListener("hashchange", ...)` | `static/script.js` |
| 28 | Low | `loadClaimsPage()` could leave dropdown blank if preselected item became recovered | Verified option existence before setting `select.value` | `static/script.js` |
| 29 | Low | `tagHtml()` did not sanitize class name suffix | Stripped non-`[a-z0-9_-]` chars | `static/script.js` |
| 30 | Low | HTML forms lacked `maxlength` matching backend limits | Added matching `maxlength` attributes | `templates/index.html` |
| 31 | Low | Mobile (`<= 780px`) `.wide-group input` could cause tight overflow | Added responsive padding, wrapping `.control-group`, and full-width `.wide-group input` | `static/style.css` |
| 32 | Low | Same-day match text said `"Found 0 day(s) after lost date"` | Updated to `"Found on the same date"` | `dsa/matching.py` |

---

## 4. Test Execution Matrix

All 17 automated tests were executed locally via `python -m unittest discover -s tests -v` (**17 passed, 0 failed, `5.023s`**).

| Area | Test Case | Expected Result | Actual Result | Status |
|---|---|---|---|---|
| Seed Data | `test_seed_dataset_requirements` | ≥50 items, duplicate names present | Passed (`test_dsa.py`) | **PASS** |
| F1 Linked List | `test_f1_linked_list_crud` | Insert, find, update, delete, missing delete | Passed (`test_dsa.py`) | **PASS** |
| F1 Linked List | `test_insert_traverse_update_delete_edges` | Empty delete, head/middle/tail/single-node delete | Passed (`test_audit.py`) | **PASS** |
| F2 Hash Table | `test_f2_linear_search_and_hash_collisions` | Chaining collisions, duplicate names, missing key | Passed (`test_dsa.py`) | **PASS** |
| F2 Hash Table | `test_collision_chaining_update_delete_and_list_helpers` | Update, delete, list helper cleanup | Passed (`test_audit.py`) | **PASS** |
| F2 Linear Search | `test_linear_search_all_cases` | Exact, partial, case, category, duplicate, empty, missing | Passed (`test_audit.py`) | **PASS** |
| F3 Sorting | `test_f3_sorting_algorithms_match` | Bubble & Insertion match on name/date | Passed (`test_dsa.py`) | **PASS** |
| F3 Sorting | `test_sort_edges_and_invalid_dates` | Empty/single, invalid dates last, non-mutation | Passed (`test_audit.py`) | **PASS** |
| F4 Matching | `test_f4_category_hash_matching` | `CF1001` → `CF1002`; `CF1027` → 0 matches | Passed (`test_dsa.py`) | **PASS** |
| F4 Matching | `test_matching_rules_and_recovered_exclusion` | Exact/similar included; unrelated/recovered/wrong-cat excluded; same-day wording | Passed (`test_audit.py`) | **PASS** |
| F5 Claim Queue | `test_f5_claim_queue_fifo` | Strict FIFO enqueue/peek/dequeue, empty safe | Passed (`test_dsa.py`) | **PASS** |
| F6 Undo Stack | `test_f6_undo_stack_lifo` | Strict LIFO push/peek/pop, empty safe | Passed (`test_dsa.py`) | **PASS** |
| F7 Performance | `test_f7_performance_benchmarks` | Runs 50, 100, 500; sort outputs match | Passed (`test_dsa.py`) | **PASS** |
| F7 Performance | `test_performance_api_real_timings` | Real `perf_counter()` measurements printed & valid | Passed (`test_audit.py`, see Section 7) | **PASS** |
| Engine E2E | `test_engine_end_to_end_undo_and_claim` | Delete → Undo sync; approve claim → recovered | Passed (`test_dsa.py`) | **PASS** |
| API & Security | `test_routes_and_security_validation` | Non-dict JSON 400, null/bad types, unpadded date 400, blank PIN 403, dup 409, lost/recovered claim 400, SQLi, XSS | Passed (`test_audit.py`) | **PASS** |
| Workflows A–E | `test_workflows_a_through_e_and_persistence` | Workflows A–E, dup claim 409, multi-claim same item, `found`→`lost` approve block, restart persistence, DB tables | Passed (`test_audit.py`) | **PASS** |
| App Startup | `python app.py` | Starts cleanly on `http://127.0.0.1:5000` | Started cleanly (`Debug mode: off`, no errors) | **PASS** |
| Live Browser UI | Click all 10 pages, forms, Reset, mobile ~375px, DevTools console | Clean simple UI, 0 console/network errors | Browser MCP server unavailable in environment | **NOT TESTED** |
| Live `campusfind.db` Inspection | Query live seeded DB rows directly | Intact 60 items + 4 claims | Automated temp-DB tests passed; live DB not queried directly | **NOT TESTED** |
| Live Render Deployment | Deploy & verify live URL | Public HTTPS app working | Not yet deployed | **NOT TESTED** |

*Summary:* **18 PASS**, **0 FAIL**, **3 NOT TESTED** (manual live browser check, direct query of live `campusfind.db`, and live cloud deployment).

---

## 5. Actual Performance Benchmark Results (Measured)

Captured directly from `python -m unittest discover -s tests -v` (`test_performance_api_real_timings`):

### Search: Linear Search vs Hash Table Lookup (ID)
| Input Size (n) | Linear Comparisons | Linear Time (ms) | Hash Probes | Hash Time (ms) | Hash Collisions (Table) |
|---:|---:|---:|---:|---:|---:|
| 50 | 50 | 0.0041 | 1 | 0.0050 | 3 |
| 100 | 100 | 0.0065 | 2 | 0.0042 | 1 |
| 500 | 500 | 0.0290 | 1 | 0.0024 | 122 |

*Observation:* Linear Search comparisons grow strictly linearly (`50 → 100 → 500`, `O(n)`), while Hash Table probes remain constant (`1–2` probes, `O(1)` average). At `n=500`, Hash Lookup was **~12× faster** (`0.0024 ms` vs `0.0290 ms`).

### Sorting by Item Name: Bubble Sort vs Insertion Sort
| Input Size (n) | Bubble Comps | Bubble Swaps | Bubble Time (ms) | Insertion Comps | Insertion Shifts | Insertion Time (ms) | Outputs Match? |
|---:|---:|---:|---:|---:|---:|---:|---|
| 50 | 1,225 | 574 | 1.4953 | 619 | 574 | 0.4908 | Yes |
| 100 | 4,740 | 1,859 | 5.4574 | 1,958 | 1,859 | 1.3948 | Yes |
| 500 | 123,475 | 58,713 | 132.3712 | 59,209 | 58,713 | 41.8953 | Yes |

### Sorting by Date: Bubble Sort vs Insertion Sort
| Input Size (n) | Bubble Comps | Bubble Swaps | Bubble Time (ms) | Insertion Comps | Insertion Shifts | Insertion Time (ms) | Outputs Match? |
|---:|---:|---:|---:|---:|---:|---:|---|
| 50 | 1,219 | 569 | 23.0418 | 616 | 569 | 4.6641 | Yes |
| 100 | 4,779 | 2,677 | 59.8862 | 2,771 | 2,677 | 20.6936 | Yes |
| 500 | 124,399 | 62,644 | 1,658.8112 | 63,135 | 62,644 | 396.6259 | Yes |

*Observations:*
- Both algorithms exhibit `O(n²)` growth: increasing `n` by `10×` (`50 → 500`) multiplies comparisons by `~101×` (`1,225 → 123,475` for Bubble Sort by name).
- Insertion Sort consistently performs **~half the comparisons** and runs **~3–4× faster** than Bubble Sort on the exact same input while making the exact same number of swaps/shifts (`inversions`).
- **Why `Sort(date)` takes longer than `Sort(name)`:** `_get_sort_key()` calls `datetime.strptime(raw, "%Y-%m-%d")` during each comparison to preserve `O(1)` auxiliary space without precomputing an `O(n)` key array. This is a great viva talking point explaining real-world constant-factor overhead vs asymptotic complexity.

### Verified Theoretical Complexity
| Module / Data Structure | Best Time | Average Time | Worst Time | Space |
|---|---|---|---|---|
| F1: Singly Linked List (`insert_end` / find / update / delete) | O(1) insert / O(1) head | O(n) | O(n) | O(n) |
| F2: Linear Search | O(1) (scan all: O(n)) | O(n) | O(n) | O(1) aux / O(k) results |
| F2: Hash Table (Separate Chaining) | O(1) | O(1) | O(n) | O(n) |
| F3: Bubble Sort (early exit) | O(n) | O(n²) | O(n²) | O(1) aux / O(n) copy |
| F3: Insertion Sort | O(n) | O(n²) | O(n²) | O(1) aux / O(n) copy |
| F4: Category Hash Table Matching | O(1) lookup | O(1 + c) | O(n) | O(n) |
| F5: Linked Queue (FIFO) | O(1) | O(1) | O(1) | O(n) |
| F6: Linked Stack (LIFO) | O(1) | O(1) | O(1) | O(n) |

---

## 6. Database & Security Verification

- **Database schema (`items`, `deleted_items`, `claims`):** Verified automatically via `test_workflows_a_through_e_and_persistence` (including persistence across simulated engine restarts).
- **SQL Injection & XSS:** Parameterized `?` queries + hardcoded column whitelist in `update_item`; `escapeHtml()` on all dynamic user text in `static/script.js` + CSS class sanitization in `tagHtml()`.
- **Authorization & Input Validation:** Verified via `test_routes_and_security_validation` (403 on wrong/empty Reviewer PIN for delete & claim review, 400 on malformed JSON/types/unpadded dates/lost or recovered claims, 409 on duplicate active items and duplicate pending claims).
- **Remaining Limitations:**
  - `PUT /api/items/<id>` and `POST /api/undo` are intentionally not PIN-gated in this simple student version.
  - No CSRF tokens or per-user login sessions (single shared `REVIEWER_PIN`, defaulting to `"1234"` locally only).
  - Free-tier cloud hosting with ephemeral disk (e.g., Render free tier) resets `campusfind.db` on restart and re-seeds the 60 demo records.
  - `get_dashboard_summary()` uses Python's `sorted()` only for displaying the 10 most recent items on the Dashboard (all F3 sorting uses manual Bubble Sort / Insertion Sort).

---

## 7. Manual Pre-Submission Checklist

Since your app is already running on `http://127.0.0.1:5000`, spend 2–3 minutes clicking through:
1. Open `http://127.0.0.1:5000` with DevTools Console (**F12**) open — confirm **0 red console/network errors**.
2. Visit all 10 sidebar links (Home, Report Lost, Report Found, View All Items, Search Items, Match Suggestions, Claims, Undo Delete, Performance Analysis, About Project).
3. On **Report Lost Item**, type a test name and click **Reset** — confirm the name clears and Date stays today.
4. Test browser **Back / Forward** buttons between sidebar tabs.
5. On **View All Items**, choose **Compare Both** → **Apply** and check the comparison table.
6. On **Claims**, try approving with a wrong PIN (should show error), then with `1234` (if testing on demo data — or delete `campusfind.db` afterward to restore a clean 60-record seed).
7. On **View All Items**, delete an item with PIN `1234`, then visit **Undo Delete** and restore it.
8. On **Performance Analysis**, click **Run Benchmark** and take a screenshot for your report/viva.
9. Resize your browser window to ~375px width (or DevTools Device Toolbar) and verify navigation and tables stay usable.
10. **Optional Deployment:** Push to GitHub, deploy on Render (`pip install -r requirements.txt`, `gunicorn app:app`), set a private `REVIEWER_PIN` in Render Environment Variables, verify the live URL, and paste it into `README.md`.
