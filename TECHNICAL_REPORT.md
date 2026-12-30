# CampusFind — Technical Project Report

**Course:** Data Structures and Algorithms (B.Tech., V Semester, 2026–27)  
**Institution:** Chanakya University, Bangalore — School of Engineering  
**Assessment:** Summative Assessment: Mini-Project (Individual) | Maximum Marks: 100  
**Submission Date:** 28-12-2026  
**Student Name:** *(Enter your full name)*  
**Roll Number / USN:** *(Enter your roll number / USN)*  
**GitHub Repository:** https://github.com/durgamganeshkumar5-alt/Campus_Lost_and_Found_DSA  
**Live Deployed URL:** https://campus-lost-and-found-dsa.onrender.com  

---

## 1. Problem

### 1.1 Background
Students and faculty frequently misplace belongings such as ID cards, books, keys, water bottles, and electronic accessories on campus. Lost and found reports are usually scattered across messaging groups, physical notice boards, and word of mouth, making it slow and unreliable to locate items or confirm ownership.

### 1.2 Problem Statement
Design, develop, test, and deploy **CampusFind**, a DSA-based campus lost and found management web application where users can:
- Report lost or found items,
- View, edit, and delete item records (with reviewer-restricted deletion and undo),
- Search records sequentially and via exact hash lookup,
- Sort records using two comparison-based sorting algorithms and compare their behavior,
- Receive rule-based potential match suggestions for lost items,
- Submit claims for found items and have an authorized reviewer verify them in strict FIFO order before marking an item as recovered,
- Measure and compare algorithm performance against theoretical time and space complexity.

### 1.3 Objectives
1. Implement **Singly Linked List**, **Hash Table (Separate Chaining)**, **FIFO Linked Queue**, and **LIFO Linked Stack** from scratch in Python.
2. Apply **Linear Search**, **Hash Table Lookup**, **Bubble Sort**, **Insertion Sort**, and **category-indexed rule-based matching** to a practical campus workflow.
3. Measure and explain empirical performance (execution time, comparisons, swaps/shifts) against theoretical time and space complexity on input sizes of `50`, `100`, and `500` records.
4. Build a functional web application using Flask, SQLite, HTML, CSS, and JavaScript, maintain it on GitHub, and deploy it live on Render.

---

## 2. Design

### 2.1 Functional Flow & Architecture

```mermaid
flowchart TD
    UI["Web UI (HTML, CSS, JavaScript)"] --> API["Flask Backend (app.py)"]
    API --> ENG["CampusFindEngine (database.py)"]
    ENG --> DB[("SQLite (campusfind.db)")]
    ENG --> LL["ItemLinkedList (F1)"]
    ENG --> HTID["HashTable: id_table (F2)"]
    ENG --> HTN["HashTable: name_table (F2)"]
    ENG --> HTC["HashTable: category_table (F4)"]
    ENG --> Q["ClaimQueue FIFO (F5)"]
    ENG --> ST["UndoStack LIFO (F6)"]
    API --> SRCH["search.py (F2)"]
    API --> SORT["sorting.py (F3)"]
    API --> MATCH["matching.py (F4)"]
    API --> PERF["performance.py (F7)"]
```

### 2.2 Technology Stack

| Layer | Technology / Tool | Role in CampusFind |
|---|---|---|
| Backend & API | Python 3, Flask (`>=3.0.0`), Gunicorn (`>=22.0.0`) | Serves UI, REST API endpoints, validation, and production WSGI server |
| Core DSA Layer | Pure Python (`dsa/` package) | All required data structures and algorithms implemented from scratch |
| Frontend | HTML5, CSS3, Vanilla JavaScript | 10-section single-page interface (`templates/index.html`, `static/`) |
| Persistence | SQLite (`campusfind.db`) | Persists items, deleted stack items, and claims across restarts |
| Version Control & Hosting | Git, GitHub, Render (`render.yaml`) | Source control and public cloud deployment |

### 2.3 Module Mapping (F1–F7)

| Module | Requirement | Data Structure / Algorithm | Source File(s) |
|---|---|---|---|
| **F1** | Add, view, edit, delete item records | Singly Linked List (`ItemLinkedList`) | `dsa/linked_list.py` |
| **F2** | Search by name/category; exact lookup by ID/name | Linear Search & Hash Table (`HashTable`) | `dsa/search.py`, `dsa/hash_table.py` |
| **F3** | Sort by name or date & compare outputs | Bubble Sort & Insertion Sort | `dsa/sorting.py` |
| **F4** | Potential match suggestions for lost items | Category Hash Table + Rule-based Filter | `dsa/matching.py` |
| **F5** | Submit & verify claims in FIFO order | Linked Queue (`ClaimQueue`) | `dsa/queue_ds.py` |
| **F6** | Undo recently deleted records in LIFO order | Linked Stack (`UndoStack`) | `dsa/stack_ds.py` |
| **F7** | Execution time, comparisons & complexity view | Synthetic benchmark (`50`, `100`, `500`) | `dsa/performance.py` |

### 2.4 Database Schema (`database.py`)
SQLite acts strictly as a persistence store; all active listing, lookup, sorting, matching, claim ordering, and undo operations run through the in-memory DSA structures inside `CampusFindEngine`, which loads from SQLite on startup and synchronizes changes on every write.

1. **`items`**: `id` (`TEXT PRIMARY KEY`), `name`, `category`, `description`, `location`, `date`, `report_type` (`CHECK IN ('lost', 'found')`), `status` (`CHECK IN ('active', 'recovered')`), `created_at`.
2. **`deleted_items`**: `stack_id` (`INTEGER PRIMARY KEY AUTOINCREMENT`), `item_id`, `name`, `category`, `description`, `location`, `date`, `report_type`, `status`, `deleted_at`.
3. **`claims`**: `claim_id` (`INTEGER PRIMARY KEY AUTOINCREMENT`), `item_id`, `item_name`, `claimant_name`, `contact_info`, `proof_description`, `status` (`CHECK IN ('pending', 'approved', 'rejected')`), `reviewer_note`, `created_at`, `reviewed_at`.

> **Design Note:** `claims.item_id` intentionally omits `ON DELETE CASCADE` / `RESTRICT` so that deleting an item moves it temporarily to `deleted_items` for F6 Undo without destroying existing claim history.

### 2.5 REST API Endpoints (`app.py`)

| Method & Path | Purpose | Module / Auth |
|---|---|---|
| `GET /` | Serves the single-page UI (`templates/index.html`) | UI |
| `GET /api/dashboard` | Summary counts, recent 10 items, hash table stats | Overview |
| `GET /api/items` | Lists items from `ItemLinkedList` (optional `type`, `status` filter) | F1 |
| `POST /api/items` | Validates, checks duplicate active report, adds item, returns F4 matches if `lost` | F1, F4 |
| `PUT /api/items/<item_id>` | Updates item fields in SQLite + Linked List and rebuilds hash indexes | F1 |
| `DELETE /api/items/<item_id>` | Deletes item and pushes it onto `UndoStack` | F1, F6, Reviewer PIN |
| `GET /api/search/linear` | Linear search by partial `name` and/or exact `category` | F2 |
| `GET /api/search/hash` | Exact lookup by `id` or normalized `name` with bucket/collision metrics | F2 |
| `GET /api/sort` | Sorts by `name` or `date` (`asc`/`desc`) using `bubble`, `insertion`, or `compare` | F3 |
| `GET /api/matches/<item_id>` | Returns scored match candidates and reasons for a lost item | F4 |
| `GET /api/claims` | Returns pending FIFO queue items and processed claim history | F5 |
| `POST /api/claims` | Enqueues a new claim for an active found item (duplicate-protected) | F5 |
| `POST /api/claims/process` | Dequeues and approves/rejects only the front pending claim | F5, Reviewer PIN |
| `GET /api/undo` | Lists deleted items from stack top (most recent) to bottom | F6 |
| `POST /api/undo` | Pops top item from `UndoStack` and restores to Linked List + Hash Tables | F6 |
| `GET /api/performance` | Runs synthetic benchmark across `n = 50, 100, 500` | F7 |

### 2.6 Security, Privacy & Input Validation
- **Private Reviewer Actions:** Claim approval/rejection (`POST /api/claims/process`) and item deletion (`DELETE /api/items/<id>`) require a `REVIEWER_PIN` checked via constant-time `hmac.compare_digest()`. The server reads `REVIEWER_PIN` from the environment (defaulting to `"1234"` only for local/demo fallback if unset).
- **No Real Personal Data:** All 60 seeded items and 4 seeded claims use fictional placeholders (e.g., `Demo Student A`, `student.a@example.edu`).
- **Validation & Safety:** Rejects non-object JSON bodies, enforces strict `YYYY-MM-DD` dates, caps field lengths (`name/location <= 120`, `category <= 60`, `description/proof <= 500`, `reviewer_note <= 300`), and returns HTTP `409` on identical duplicate active item reports or duplicate pending claims.

---

## 3. Data Structures

All four core data structures are implemented manually inside `dsa/` without delegating their structure logic to external libraries or SQL queries.

### 3.1 Singly Linked List (`dsa/linked_list.py` — F1)
- **Classes:** `Node(data)` with `data` and `next`; `ItemLinkedList` maintaining `head`, `tail`, and `_count`.
- **Operations:**
  - `insert_end(item_data)` — Appends a shallow copy of the item dictionary at `tail` in **O(1)**.
  - `find_by_id(item_id)` — Sequential traversal from `head` in **O(n)**.
  - `update(item_id, updated_fields)` — Finds matching node and updates fields in place in **O(n)**.
  - `delete(item_id)` — Unlinks target node, updates `head` or `tail` edge cases properly, decrements `_count`, returns removed record in **O(n)**.
  - `to_list()` — Copies all records in insertion order for API responses and sorting in **O(n)**.
- **Why chosen:** Demonstrates explicit pointer manipulation while keeping tail insertions constant-time and storing records cleanly as the primary in-memory source of truth.

### 3.2 Hash Table with Separate Chaining (`dsa/hash_table.py` — F2, F4)
- **Helper:** `normalize_text(text)` trims whitespace, lowercases, and collapses internal spaces (`" ".join(str(text).strip().lower().split())`).
- **Hash Function:** Polynomial rolling hash modulo prime table capacity:
  `hash_value = (hash_value * 31 + ord(ch)) % self.capacity`
- **Collision Resolution:** Each bucket is a Python list of `[key, value]` pairs (separate chaining). Multiple colliding keys reside safely inside the same bucket chain.
- **Multi-Value Indexing:** `append_to_list_value(key, item)` and `remove_from_list_value(key, item_id)` store lists of records under one key so duplicate names (F2) and items sharing a category (F4) are preserved without overwriting.
- **Configured Capacities:**
  - `id_table`: prime capacity `53` (keys: uppercase IDs such as `CF1001`).
  - `name_table`: prime capacity `53` (keys: normalized item names such as `black water bottle`).
  - `category_table`: prime capacity `19` (keys: normalized category of active `found` items only).
  - Benchmark `id_table`: `max(31, n * 2 + 1)` to keep load factor below `0.5`.
- **Observability:** `get_with_metrics(key)` returns `found`, `bucket_index`, `bucket_length`, `collision_in_bucket`, and `comparisons` (probes). `stats()` reports `capacity`, `keys_stored`, `used_buckets`, `collision_buckets`, `total_collisions`, `max_chain_length`, and `load_factor`.

### 3.3 Linked FIFO Queue (`dsa/queue_ds.py` — F5)
- **Classes:** `QueueNode(data)` and `ClaimQueue` with `front`, `rear`, and `_count`.
- **Operations:**
  - `enqueue(claim_data)` — Adds a new claim to `rear` in **O(1)**.
  - `dequeue()` — Removes and returns the oldest claim from `front` (resets `rear = None` when emptying) in **O(1)**.
  - `peek()` — Inspects the front claim without removal in **O(1)**.
  - `is_empty()`, `size()`, `clear()`, `to_list()` (attaches 1-based `queue_position`).
- **Enforcement:** `process_front_claim()` in `database.py` always reads and dequeues `front`, guaranteeing strict First-In, First-Out fairness. The UI renders Approve/Reject controls only for queue position `1`.

### 3.4 Linked LIFO Stack (`dsa/stack_ds.py` — F6)
- **Classes:** `StackNode(data)` and `UndoStack` with `top` and `_count`.
- **Operations:**
  - `push(item_data)` — Inserts a deleted item at `top` in **O(1)**.
  - `pop()` — Removes and returns the most recently deleted item in **O(1)**.
  - `peek()` — Views the top deleted item without removal in **O(1)**.
  - `is_empty()`, `size()`, `clear()`, `to_list()` (attaches 1-based `stack_position`).
- **Index Synchronization:** On `undo_last_delete()`, the restored item is removed from `deleted_items`, re-inserted into `items`, appended to `ItemLinkedList`, and all three hash tables are rebuilt via `rebuild_hash_indexes()`.

---

## 4. Algorithms

### 4.1 Searching Algorithms (`dsa/search.py` — F2)
1. **Linear Search (`linear_search`)**: Scans every item sequentially, matching partial normalized substring on `name` and/or exact normalized match on `category`. Counts comparisons, measures runtime with `time.perf_counter()`, and returns all matches (`O(k)` output space). When both filters are empty, it scans and returns all items (1 comparison per item).
2. **Hash Table Lookup (`hash_lookup_by_id`, `hash_lookup_by_name`)**: Computes the polynomial rolling hash directly to locate the bucket, probes only the chain in that bucket, gracefully returns `found: False` for missing keys, and reports `bucket_index`, `collision_in_bucket`, `comparisons`, and `time_ms`.

### 4.2 Sorting Algorithms (`dsa/sorting.py` — F3)
Both algorithms sort a non-mutating copy of the input list by `name` (normalized text) or `date` (`YYYY-MM-DD`, with a sentinel tuple `(True, None)` so missing/invalid dates always sort to the end in both ascending and descending orders):
1. **Bubble Sort (`bubble_sort`)**: Adjacent comparisons and swaps with an early-exit `swapped` flag (achieves **O(n)** best-case on already sorted inputs). Tracks `comparisons` and `swaps`.
2. **Insertion Sort (`insertion_sort`)**: Builds a sorted prefix by shifting larger (or smaller, when descending) elements rightward to insert `current_item`. Tracks `comparisons` and `shifts`.
3. **Side-by-Side Comparison (`compare_sorts`)**: Runs both algorithms on the exact same input copy, verifies sorted-key equality (`outputs_match`), and returns metrics for both side by side.

### 4.3 Rule-Based Match Suggestions (`dsa/matching.py` — F4)
1. Normalize the lost item's category and look up active `found` candidates in `category_table` (**O(1)** average bucket lookup).
2. Tokenize names and locations by lowercasing, splitting on spaces/`-`/`/`, removing tokens shorter than 2 characters and stop words (`the, a, an, of, in, on, at, with, my, and, for, to`).
3. Score every active `found` candidate using transparent rules:

| Rule | Condition | Points | Reason Recorded |
|---|---|---|---|
| Category | Same bucket in `category_table` | `+1` | `Same category (<category>)` |
| Name Similarity | Exact normalized match | `+4` | `Exact same item name` |
| Name Similarity | Substring match (either direction) | `+3` | `Very similar item name` |
| Name Similarity | Shared non-stop-word token(s) | `+2` | `Shared name word(s): ...` |
| Location Similarity | Exact normalized match | `+3` | `Same location (<location>)` |
| Location Similarity | Shared location word(s) | `+2` | `Nearby/similar location word(s): ...` |
| Date Proximity | Same date (`diff = 0`) | `+2` | `Found on the same date` |
| Date Proximity | `1 <= diff <= 3` days after lost | `+2` | `Found X day(s) after lost date` |
| Date Proximity | `4 <= diff <= 7` days after lost | `+1` | `Found X day(s) after lost date` |
| Date Proximity | `-2 <= diff < 0` days | `+1` | `Reported around the same date` |

4. Keep only candidates with **`score >= 3`** (ensuring at least one matching rule beyond category), sort them descending by `score`, and attach the explicit disclaimer that a suggestion is **not proof of ownership**.

### 4.4 Performance Benchmark (`dsa/performance.py` — F7)
Generates deterministic synthetic datasets (`random.Random(42 + n)`) of sizes **`50`**, **`100`**, and **`500`** records (`BM0001`..`BM0500`) across 20 sample names, 8 categories, and 10 locations, and measures:
- **Search:** Linear exact-ID scan for the last element (`dataset[n - 1]`) vs. `HashTable` ID lookup, plus an unsuccessful `linear_search` for `"NonExistentItemXYZ"`.
- **Sorting (Name & Date):** `compare_sorts()` for both `name` and `date`, recording comparisons, swaps/shifts, runtime (`ms`), and `outputs_match`.

---

## 5. Complexity Analysis

### 5.1 Theoretical Time & Space Complexity

| Module / Data Structure | Primary Operation | Best Time | Average Time | Worst Time | Space |
|---|---|---|---|---|---|
| F1: Singly Linked List | Insert tail / Find / Update / Delete | O(1) insert / O(1) head | O(n) | O(n) | O(n) |
| F2: Linear Search | Search by name or category | O(1) early exit (O(n) scan all) | O(n) | O(n) | O(1) aux / O(k) results |
| F2: Hash Table (Chaining) | Exact lookup by ID or normalized name | O(1) | O(1) | O(n) | O(n) |
| F3: Bubble Sort | Sort by name or date | O(n) (early exit) | O(n²) | O(n²) | O(1) aux / O(n) copy |
| F3: Insertion Sort | Sort by name or date | O(n) | O(n²) | O(n²) | O(1) aux / O(n) copy |
| F4: Category Hash Matching | Candidate fetch + rule filter | O(1) lookup | O(1 + c) | O(n) | O(n) |
| F5: Linked Queue (FIFO) | Enqueue / Dequeue / Peek | O(1) | O(1) | O(1) | O(n) |
| F6: Linked Stack (LIFO) | Push / Pop / Peek | O(1) | O(1) | O(1) | O(n) |

*Note: `c` = number of active found items in the queried category; `k` = number of matched items returned.*

### 5.2 Empirical Benchmark Summary (`n = 50, 100, 500`)

> **Note on Recording Live Measurements:** Automated shell execution was unavailable while drafting this report, so live wall-clock timings (`ms`) are **not fabricated** below. Record exact values by opening **Performance Analysis** on https://campus-lost-and-found-dsa.onrender.com and clicking **Run Benchmark (50, 100, 500 records)** (or calling `GET /api/performance`).

#### Table 5.2a — Search Comparison (Target = last item `BM0050`, `BM0100`, `BM0500`)

| `n` | Linear Comps (Exact Last) | Linear Unsuccessful Comps | Linear Time (ms) | Hash Probes | Hash Time (ms) | Collisions |
|---:|---:|---:|---:|---:|---:|---:|
| 50 | `50` *(exact by algorithm)* | `50` *(exact)* | *(record live)* | *(record live)* | *(record live)* | *(record live)* |
| 100 | `100` *(exact by algorithm)* | `100` *(exact)* | *(record live)* | *(record live)* | *(record live)* | *(record live)* |
| 500 | `500` *(exact by algorithm)* | `500` *(exact)* | *(record live)* | *(record live)* | *(record live)* | *(record live)* |

#### Table 5.2b — Sorting Comparison (by Item Name & Date)

| Field | `n` | Bubble Comps | Bubble Swaps | Bubble Time (ms) | Insertion Comps | Insertion Shifts | Insertion Time (ms) | Match? |
|---|---:|---:|---:|---:|---:|---:|---:|:---:|
| Name | 50 | *(record live)* | *(record live)* | *(record live)* | *(record live)* | *(record live)* | *(record live)* | *(Yes)* |
| Name | 100 | *(record live)* | *(record live)* | *(record live)* | *(record live)* | *(record live)* | *(record live)* | *(Yes)* |
| Name | 500 | *(record live)* | *(record live)* | *(record live)* | *(record live)* | *(record live)* | *(record live)* | *(Yes)* |
| Date | 50 | *(record live)* | *(record live)* | *(record live)* | *(record live)* | *(record live)* | *(record live)* | *(Yes)* |
| Date | 100 | *(record live)* | *(record live)* | *(record live)* | *(record live)* | *(record live)* | *(record live)* | *(Yes)* |
| Date | 500 | *(record live)* | *(record live)* | *(record live)* | *(record live)* | *(record live)* | *(record live)* | *(Yes)* |

### 5.3 Expected Scaling Behavior
- **Linear Search vs. Hash Lookup:** Increasing `n` by `10×` (`50 → 500`) increases Linear Search comparisons exactly `10×` (`50 → 500`), confirming **O(n)** growth. Hash Table lookups remain near **O(1)** probes because `capacity = max(31, 2n + 1)` keeps the load factor below `0.5`.
- **Bubble Sort vs. Insertion Sort:** Increasing `n` by `10×` (`50 → 500`) increases comparisons roughly `100×` (e.g., for `n = 500`, Bubble Sort performs up to `n(n - 1) / 2 = 124,750` comparisons in the worst case), confirming **O(n²)** behavior. Insertion Sort stops inner comparisons as soon as the insertion position is found and performs shifts instead of 3-assignment swaps, so it typically completes faster on the same input.

---

## 6. Data and Testing

### 6.1 Synthetic Seed Dataset (`seed_data.py`)
- **Total Records:** **60** (`CF1001`–`CF1060`) — exceeds the minimum requirement of 50 records.
- **Breakdown:** **30 Lost** (29 active, 1 recovered) and **30 Found** (26 active, 4 recovered); total **55 active**, **5 recovered**.
- **Duplicate Names Included:** `Black Water Bottle` (4), `Student ID Card` (3), `Casio Calculator` (3), `USB Flash Drive` (3), `Blue Umbrella` (2), `Data Structures Textbook` (2), `Black Leather Wallet` (2), `Green Lab Manual` (2), `Silver Wrist Watch` (2), `Spiral Notebook` (2).
- **Match & No-Match Cases:** 8 clear lost/found match pairs (e.g., `CF1001` ↔ `CF1002`), plus unmatched lost item `CF1027` (`Red Violin Bow`, category `Other`).
- **Seeded Claims (4 total, fictional):**
  1. `CF1023` — `Demo Student A` (**approved**)
  2. `CF1002` — `Demo Student B` (**pending**, FIFO pos 1)
  3. `CF1009` — `Demo Student C` (**pending**, FIFO pos 2)
  4. `CF1014` — `Demo Student D` (**pending**, FIFO pos 3)

### 6.2 Automated Unit Tests (`tests/test_dsa.py`)
Run command: `python -m unittest discover -s tests -v`

| Test Method | Coverage | Key Input | Expected Output |
|---|---|---|---|
| `test_seed_dataset_requirements` | Seed count & duplicates | `SEED_ITEMS` | `len >= 50` (60), duplicate names exist |
| `test_f1_linked_list_crud` | Insert, find, update, delete, missing | `CF1`, `CF2`, `MISSING` | Size `2 → 1`; `delete("MISSING")` returns `None` |
| `test_f2_linear_search_and_hash_collisions` | Forced chaining collisions, missing keys, duplicates | `capacity=3/5`, `"  black   WATER bottle "`, `"Violin"`, `"CF9999"` | `total_collisions > 0`; dup count `2`; miss count `0` with `n` comps |
| `test_f3_sorting_algorithms_match` | Bubble vs Insertion parity | `SEED_ITEMS[:20]`, `name` asc & `date` desc | `outputs_match == True` |
| `test_f4_category_hash_matching` | Match pair & no-match case | `CF1001`, `CF1027` | `CF1001` top match is `CF1002` (`>= 2` reasons); `CF1027` returns `[]` |
| `test_f5_claim_queue_fifo` | Empty dequeue & FIFO order | Claims `1`, `2` | Empty returns `None`; dequeues `1` then `2` |
| `test_f6_undo_stack_lifo` | Empty pop & LIFO order | `CF1001`, `CF1002` | Empty returns `None`; pops `CF1002` then `CF1001` |
| `test_f7_performance_benchmarks` | Benchmark pipeline | `sizes=(50, 100, 500)` | 3 rows each for search/name/date; all `outputs_match == True` |
| `test_engine_end_to_end_undo_and_claim` | SQLite + DSA sync | Delete/undo `CF1001`; approve front claim `CF1002` | Size `60 → 59 → 60`; `CF1002` becomes `recovered` |

*(Record the terminal output of `python -m unittest discover -s tests -v` when submitting the final PDF/DOCX.)*

### 6.3 Manual Functional Test Cases

| Case ID | Scenario | Test Input / Action | Expected Result | Complexity |
|---|---|---|---|---|
| **T1** | Duplicate name lookup | Search → Hash Table → *Exact Normalized Name* → `black water bottle` | Returns 4 records (`CF1001`–`CF1004`), displays bucket index & collision flag | O(1) avg |
| **T2** | Unsuccessful linear search | Search → Linear Search → Name: `Violin` | `0` results; comparisons equal total active records | O(n) |
| **T3** | Unsuccessful hash lookup | Search → Hash Table → ID: `CF9999` | `found: False`, missing key message & probe count | O(1) avg |
| **T4** | Match suggestions (positive) | Match Suggestions → select `CF1001` (*Black Water Bottle*) | Top candidate `CF1002` (score `10`: category +1, exact name +4, same location +3, +1 day +2); also `CF1004` (6), `CF1054` (3) | O(1 + c) |
| **T5** | Match suggestions (no-match) | Match Suggestions → select `CF1027` (*Red Violin Bow*) | `0` suggestions (only active `Other` found item is `CF1056` *Lab Coat White*, score `2 < 3`) | O(1 + c) |
| **T6** | Sorting parity | View All Items → Algorithm: *Compare Both* → Apply | Both algorithms report matching outputs, with Bubble swaps vs Insertion shifts | O(n²) avg |
| **T7** | FIFO claim verification | Claims → enter Reviewer PIN → Approve/Reject queue position `1` | Only front claim (`CF1002`) has buttons; approving marks `CF1002` `recovered` and promotes `CF1009` | O(1) |
| **T8** | Empty queue / stack handling | Attempt undo with empty stack or process claim with empty queue | Returns HTTP `400` with clear empty-state message | O(1) |
| **T9** | LIFO undo after deletion | View All Items → Reviewer PIN → delete item → Undo Delete → *Undo Last Delete* | Restores most recently deleted item to Linked List, SQLite, and Hash Tables | O(1) pop + O(n) index rebuild |
| **T10** | Invalid Reviewer PIN | Delete item or process claim with wrong PIN | Rejected with HTTP `403` | O(1) |

---

## 7. Screenshots

Capture the following views from the live deployment (**https://campus-lost-and-found-dsa.onrender.com**) and insert each screenshot below when exporting this report to PDF/Word:

| # | Screenshot | What to Capture |
|---|---|---|
| 1 | **Home / Dashboard** | Summary cards (`Total`, `Lost`, `Found`, `Recovered`), recently reported items, FIFO queue & LIFO stack counters |
| 2 | **Report Lost Item + Instant Match** | Submitting a lost item and seeing immediate F4 candidate match suggestions |
| 3 | **View All Items & Sort Comparison (F1, F3)** | *Compare Both* results showing Bubble Sort vs Insertion Sort comparisons, moves, and time |
| 4 | **Search Items — Duplicate & Miss (F2)** | Hash lookup for `black water bottle` (4 matches + bucket metrics) and unsuccessful search (`CF9999` or `Violin`) |
| 5 | **Match Suggestions — Positive & No-Match (F4)** | `CF1001` (*Black Water Bottle*) matched reasons/score, and `CF1027` (*Red Violin Bow*) empty result |
| 6 | **Claims FIFO Queue (F5)** | Pending queue showing Approve/Reject buttons only on queue position `1`, plus processed claims history |
| 7 | **Undo Delete LIFO Stack (F6)** | Stack view showing a deleted item before and after clicking *Undo Last Delete* |
| 8 | **Performance Analysis (F7)** | Completed tables after clicking *Run Benchmark (50, 100, 500 records)* |
| 9 | **Unit Test Terminal Output** | Output of `python -m unittest discover -s tests -v` showing all 9 tests passing |
| 10 | **GitHub Repository & Live Render Deploy** | Repository page (`https://github.com/durgamganeshkumar5-alt/Campus_Lost_and_Found_DSA`) showing README with live URL |

---

## 8. Limitations

1. **Ephemeral Storage on Free Hosting:** On Render's free tier, `campusfind.db` may reset upon service restart or redeployment, automatically re-seeding the 60 demo records.
2. **Heuristic Matching Only:** Rule-based token/location/date matching cannot handle typos, synonyms, or image similarity, and suggestions are never proof of ownership.
3. **Fixed Hash Table Capacities:** `id_table` (`53`), `name_table` (`53`), and `category_table` (`19`) do not dynamically resize/rehash as the dataset grows, so load factor and chain lengths increase linearly for large live datasets.
4. **Quadratic Sorting Algorithms:** Bubble Sort and Insertion Sort are intentionally used per project specification (`O(n²)` average/worst) rather than `O(n log n)` algorithms such as Merge Sort or Quick Sort. Similarly, `matching.py` sorts candidate suggestions using an `O(c²)` bubble sort.
5. **Full Hash Index Rebuild on Writes:** `rebuild_hash_indexes()` reconstructs all three hash tables in **O(n)** after every add, update, delete, undo, or claim approval instead of updating only the affected entry in **O(1)**.
6. **Single-PIN Demo Authorization:** Claim verification and deletion rely on one shared `REVIEWER_PIN` (defaulting to `"1234"` if the environment variable is unset) rather than individual user accounts, hashed passwords, or session-based role-based access control.
7. **Single-Worker In-Memory State:** `app.py` instantiates a module-level `CampusFindEngine`; deploying multiple WSGI worker processes without external shared state would cause in-memory structures to diverge between workers.
8. **Micro-Benchmark Noise:** Small Python timings (`50`–`500` items) are affected by OS scheduling, CPU load, and cloud cold starts; comparison/move counts are more stable indicators of asymptotic growth than raw milliseconds.

---

## 9. Methodology

1. **Requirement Breakdown:** Mapped the problem statement into seven modular features (`F1`–`F7`) and separated all core DSA logic inside `dsa/` so web/database libraries never replace assessed implementations.
2. **From-Scratch DSA Implementation:** Built and verified `ItemLinkedList`, `HashTable`, `linear_search`/`hash_lookup`, `bubble_sort`/`insertion_sort`, `find_matches_for_lost_item`, `ClaimQueue`, `UndoStack`, and `run_performance_benchmarks` independently in pure Python.
3. **Synthetic Data Preparation:** Created `seed_data.py` with 60 realistic but fully fictional records covering duplicate names, matched pairs, no-match items, recovered items, and 4 claims.
4. **Persistence & Synchronization:** Implemented `database.py` (`CampusFindEngine`) to persist items, `deleted_items`, and `claims` in SQLite while keeping all in-memory structures synchronized across restarts and edits.
5. **API & Frontend Integration:** Developed the Flask REST API (`app.py`) with input validation, duplicate-submission guards, and `hmac.compare_digest` Reviewer PIN protection, connected to a 10-view vanilla HTML/CSS/JS frontend (`templates/index.html`, `static/`).
6. **Testing:** Authored `tests/test_dsa.py` covering all 7 modules, edge cases (collisions, missing keys, empty queue/stack, no-match case), and end-to-end persistence/undo/claim flows.
7. **Version Control & Deployment:** Excluded `campusfind.db` and `.env` via `.gitignore`, pushed source code and documentation to GitHub (`main` branch, commit `6bec5c3`), configured `render.yaml` (`pip install -r requirements.txt`, `gunicorn app:app`), deployed live to Render, and updated `README.md` with the final public URL.

---

## 10. Conclusion & Submission Links

CampusFind satisfies all seven required DSA modules (**F1–F7**) using from-scratch Python implementations integrated with a persistent Flask + SQLite web application and deployed publicly.

- **GitHub Repository:** https://github.com/durgamganeshkumar5-alt/Campus_Lost_and_Found_DSA
- **Live Application:** https://campus-lost-and-found-dsa.onrender.com
- **Key Files:** `app.py`, `database.py`, `seed_data.py`, `dsa/*.py`, `tests/test_dsa.py`, `templates/index.html`, `render.yaml`, `README.md`
