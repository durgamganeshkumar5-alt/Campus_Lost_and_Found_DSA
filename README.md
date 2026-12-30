# CampusFind — Campus Lost & Found Management System

**Course:** Data Structures and Algorithms (B.Tech V Semester, 2026–27)  
**Institution:** Chanakya University, Bangalore — School of Engineering  
**Live URL:** *(Add your deployed Render URL here after deployment)*

CampusFind is a simple student mini-project web application that centralizes campus lost and found records. All core data structures and algorithms are implemented **from scratch** in Python inside the `dsa/` folder, persisted with SQLite, served through Flask, and presented with straightforward HTML, CSS, and JavaScript.

---

## Features & DSA Modules

| Module | Feature | Data Structure / Algorithm | File |
|---|---|---|---|
| **F1** | Add, view, edit & delete item records | Singly Linked List (`ItemLinkedList`) | `dsa/linked_list.py` |
| **F2** | Search by name/category & exact lookup by ID/name | Linear Search & Hash Table (Separate Chaining) | `dsa/search.py`, `dsa/hash_table.py` |
| **F3** | Sort records by name or date & compare | Bubble Sort & Insertion Sort | `dsa/sorting.py` |
| **F4** | Potential match suggestions for lost items | Category Hash Table + Rule-based Filter | `dsa/matching.py` |
| **F5** | Submit & review item claims (FIFO) | Linked Queue (`ClaimQueue`) | `dsa/queue_ds.py` |
| **F6** | Undo recently deleted items (LIFO) | Linked Stack (`UndoStack`) | `dsa/stack_ds.py` |
| **F7** | Compare runtime, comparisons & complexity | Synthetic benchmark (50, 100, 500 records) | `dsa/performance.py` |

---

## Complexity Summary

| Data Structure / Algorithm | Best Time | Average Time | Worst Time | Space |
|---|---|---|---|---|
| Singly Linked List (insert tail / find / delete) | O(1) / O(1) | O(n) | O(n) | O(n) |
| Linear Search | O(1) (scan all: O(n)) | O(n) | O(n) | O(1) aux |
| Hash Table (Separate Chaining) | O(1) | O(1) | O(n) | O(n) |
| Bubble Sort | O(n) | O(n²) | O(n²) | O(1) aux |
| Insertion Sort | O(n) | O(n²) | O(n²) | O(1) aux |
| Category Hash Table Matching | O(1) lookup | O(1 + c) | O(n) | O(n) |
| Claim Queue (Linked FIFO) | O(1) | O(1) | O(1) | O(n) |
| Undo Stack (Linked LIFO) | O(1) | O(1) | O(1) | O(n) |

---

## Setup & Running Locally

1. **Create and activate a virtual environment (optional):**
   ```bash
   python -m venv venv
   # Windows PowerShell
   venv\Scripts\Activate.ps1
   # Linux/macOS
   source venv/bin/activate
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the unit tests:**
   ```bash
   python -m unittest discover -s tests -v
   ```

4. **Start the Flask application:**
   ```bash
   python app.py
   ```
   Open `http://127.0.0.1:5000` in your browser.

   On first run, `campusfind.db` is created automatically and seeded with **60 synthetic lost & found records** (including duplicate names, match pairs, no-match items, recovered items) and **4 sample fictional claims**.

5. **Reviewer PIN for Claim Verification & Deletion:**
   - Default demo PIN: `1234`
   - To keep verification and deletion private when deployed, set the `REVIEWER_PIN` environment variable to your own secret PIN before running.

---

## Viva / Demo Checklist

- **Duplicate names:** Go to *Search Items* → Hash Table Lookup → select *Exact Normalized Name* → search `black water bottle` (returns multiple records).
- **Unsuccessful search:** Search `Violin` in Linear Search or `CF9999` in Hash Table Lookup (shows missing key message & comparison count).
- **Match suggestions:** Go to *Match Suggestions* → select `CF1001` (*Black Water Bottle*) for matches with reasons, and `CF1027` (*Red Violin Bow*) for a no-match case.
- **Sorting comparison:** Go to *View All Items* → choose Algorithm: *Compare Both* → click *Apply* to compare Bubble Sort vs Insertion Sort on the exact same input.
- **FIFO Claim Queue:** Go to *Claims* → notice only the Front claim has Approve/Reject buttons. Enter the Reviewer PIN (`1234`) to process claims in strict FIFO order.
- **LIFO Undo Delete:** In *View All Items*, enter the Reviewer PIN (`1234`), delete any item, then go to *Undo Delete* and click *Undo Last Delete* to restore it into the Linked List and rebuild Hash Tables.
- **Performance Benchmark:** Go to *Performance Analysis* → click *Run Benchmark (50, 100, 500 records)*.

---

## Deploying to Render

1. Push this folder to a GitHub repository (do **not** commit `campusfind.db` or secrets — `.gitignore` already excludes them).
2. On [Render](https://render.com), click **New → Web Service** and connect your GitHub repository.
3. Settings:
   - **Build Command:** `pip install -r requirements.txt`
   - **Start Command:** `gunicorn app:app`
   - **Environment Variable:** `REVIEWER_PIN` = *(choose a private PIN)*
4. Deploy and copy the live URL back into this README.

---

## Note on Data Privacy & Limitations

- All seeded records and claims use synthetic placeholder data — do **not** submit real personal phone numbers or IDs on a public demo.
- Rule-based match suggestions only indicate possible candidates and are **not proof of ownership**.
- On free hosting tiers with ephemeral disks (such as Render free tier), `campusfind.db` may reset when the service restarts and will re-seed the 60 demo records automatically.
