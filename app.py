"""
CampusFind - Flask Backend Server
B.Tech V Semester DSA Mini-Project (Chanakya University, Bangalore)

All core DSA logic resides in the dsa/ package and is implemented from scratch.
"""

import hmac
import os
from datetime import datetime
from flask import Flask, render_template, request, jsonify

from database import CampusFindEngine
from dsa.hash_table import normalize_text
from dsa.search import linear_search, hash_lookup_by_id, hash_lookup_by_name
from dsa.sorting import bubble_sort, insertion_sort, compare_sorts
from dsa.matching import find_matches_for_lost_item
from dsa.performance import run_performance_benchmarks

app = Flask(__name__)
engine = CampusFindEngine()

# Simple reviewer PIN to keep claim verification & deletion private
# (set REVIEWER_PIN environment variable before deploying)
REVIEWER_PIN = os.environ.get("REVIEWER_PIN", "").strip() or "1234"


def _get_json_dict():
    """Safely parse request JSON body as a dict; reject non-object payloads."""
    raw = request.get_json(silent=True)
    if raw is None:
        return {}, None
    if not isinstance(raw, dict):
        return None, "Request body must be a JSON object."
    return raw, None


def _clean_str(data, key):
    """Extract a trimmed string field safely (handles JSON null and invalid types)."""
    val = data.get(key)
    if val is None or isinstance(val, (dict, list, bool)):
        return ""
    return str(val).strip()


def _is_valid_iso_date(date_str):
    """Return True if date_str is strictly formatted as YYYY-MM-DD."""
    try:
        parsed = datetime.strptime(date_str, "%Y-%m-%d")
        return parsed.strftime("%Y-%m-%d") == date_str
    except (ValueError, TypeError):
        return False


def _is_authorized_reviewer(pin_value):
    """Constant-time PIN comparison to avoid timing leaks."""
    candidate = str(pin_value or "").strip()
    if not candidate:
        return False
    return hmac.compare_digest(candidate, REVIEWER_PIN)


@app.route("/")
def index():
    return render_template("index.html")


# --- Dashboard ---

@app.route("/api/dashboard", methods=["GET"])
def api_dashboard():
    return jsonify(engine.get_dashboard_summary())


# --- F1: Item CRUD (Linked List + SQLite) ---

@app.route("/api/items", methods=["GET"])
def api_get_items():
    items = engine.items_list.to_list()
    report_type = request.args.get("type", "").strip().lower()
    status = request.args.get("status", "").strip().lower()

    if report_type in ("lost", "found"):
        items = [item for item in items if item["report_type"] == report_type]
    if status in ("active", "recovered"):
        items = [item for item in items if item["status"] == status]

    return jsonify({"items": items, "count": len(items)})


@app.route("/api/items", methods=["POST"])
def api_add_item():
    data, json_err = _get_json_dict()
    if json_err:
        return jsonify({"error": json_err}), 400
    name = _clean_str(data, "name")
    category = _clean_str(data, "category")
    description = _clean_str(data, "description")
    location = _clean_str(data, "location")
    item_date = _clean_str(data, "date")
    report_type = _clean_str(data, "report_type").lower()

    if not name or not category or not location or not item_date or report_type not in ("lost", "found"):
        return jsonify({"error": "Please fill in item name, category, location, date, and valid report type."}), 400
    if not _is_valid_iso_date(item_date):
        return jsonify({"error": "Invalid date format. Please use YYYY-MM-DD."}), 400
    if len(name) > 120 or len(category) > 60 or len(location) > 120 or len(description) > 500:
        return jsonify({"error": "Input length limit exceeded (name/location <= 120, category <= 60, description <= 500)."}), 400

    # Prevent accidental identical duplicate submission (double-click protection)
    norm_name = normalize_text(name)
    for existing in engine.name_table.get(norm_name) or []:
        if (
            existing["status"] == "active"
            and existing["report_type"] == report_type
            and normalize_text(existing["category"]) == normalize_text(category)
            and normalize_text(existing["location"]) == normalize_text(location)
            and existing["date"] == item_date
            and normalize_text(existing.get("description", "")) == normalize_text(description)
        ):
            return jsonify({"error": f"An identical active report already exists ({existing['id']})."}), 409

    record = engine.add_item(name, category, description, location, item_date, report_type)

    # F4: If a lost item is reported, automatically check potential matches using Category Hash Table
    suggestions = []
    if report_type == "lost":
        suggestions = find_matches_for_lost_item(record, engine.category_table)

    return jsonify({
        "message": f"Item {record['id']} added successfully.",
        "item": record,
        "suggestions": suggestions,
    }), 201


@app.route("/api/items/<item_id>", methods=["PUT"])
def api_update_item(item_id):
    data, json_err = _get_json_dict()
    if json_err:
        return jsonify({"error": json_err}), 400

    clean_payload = {}
    for req_field in ("name", "category", "location", "date"):
        if req_field in data:
            val = _clean_str(data, req_field)
            if not val:
                return jsonify({"error": f"{req_field.capitalize()} cannot be empty."}), 400
            clean_payload[req_field] = val
    if "description" in data:
        if data["description"] is not None and isinstance(data["description"], (dict, list, bool)):
            return jsonify({"error": "Description must be text."}), 400
        clean_payload["description"] = _clean_str(data, "description")
    if "report_type" in data:
        clean_payload["report_type"] = _clean_str(data, "report_type").lower()
    if "status" in data:
        clean_payload["status"] = _clean_str(data, "status").lower()

    if "date" in clean_payload and not _is_valid_iso_date(clean_payload["date"]):
        return jsonify({"error": "Invalid date format. Please use YYYY-MM-DD."}), 400
    if "name" in clean_payload and len(clean_payload["name"]) > 120:
        return jsonify({"error": "Item name must be 120 characters or fewer."}), 400
    if "location" in clean_payload and len(clean_payload["location"]) > 120:
        return jsonify({"error": "Location must be 120 characters or fewer."}), 400
    if "category" in clean_payload and len(clean_payload["category"]) > 60:
        return jsonify({"error": "Category must be 60 characters or fewer."}), 400
    if "description" in clean_payload and len(clean_payload["description"]) > 500:
        return jsonify({"error": "Description must be 500 characters or fewer."}), 400
    if "report_type" in clean_payload and clean_payload["report_type"] not in ("lost", "found"):
        return jsonify({"error": "report_type must be 'lost' or 'found'."}), 400
    if "status" in clean_payload and clean_payload["status"] not in ("active", "recovered"):
        return jsonify({"error": "status must be 'active' or 'recovered'."}), 400

    updated = engine.update_item(item_id.strip().upper(), clean_payload)
    if updated is None:
        return jsonify({"error": f"Item {item_id} not found."}), 404

    return jsonify({"message": f"Item {updated['id']} updated successfully.", "item": updated})


@app.route("/api/items/<item_id>", methods=["DELETE"])
def api_delete_item(item_id):
    data, json_err = _get_json_dict()
    if json_err:
        return jsonify({"error": json_err}), 400
    pin = request.headers.get("X-Reviewer-Pin") or _clean_str(data, "reviewer_pin")
    if not _is_authorized_reviewer(pin):
        return jsonify({"error": "Invalid Reviewer PIN. Deletion is restricted to authorized reviewers."}), 403

    removed = engine.delete_item(item_id.strip().upper())
    if removed is None:
        return jsonify({"error": f"Item {item_id} not found."}), 404

    return jsonify({
        "message": f"Item {removed['id']} deleted and pushed onto Undo Stack (LIFO).",
        "deleted_item": removed,
        "undo_stack_size": engine.undo_stack.size(),
    })


# --- F2: Search (Linear Search & Hash Table) ---

@app.route("/api/search/linear", methods=["GET"])
def api_search_linear():
    name_query = request.args.get("name", "")
    category_query = request.args.get("category", "")
    items = engine.items_list.to_list()
    result = linear_search(items, name_query=name_query, category_query=category_query)
    return jsonify(result)


@app.route("/api/search/hash", methods=["GET"])
def api_search_hash():
    lookup_type = request.args.get("by", "id").strip().lower()
    query = request.args.get("q", "").strip()

    if not query:
        return jsonify({"error": "Please enter an Item ID or exact item name."}), 400
    if lookup_type not in ("id", "name"):
        return jsonify({"error": "Lookup key must be 'id' or 'name'."}), 400

    if lookup_type == "name":
        result = hash_lookup_by_name(engine.name_table, query)
        result["table_stats"] = engine.name_table.stats()
    else:
        result = hash_lookup_by_id(engine.id_table, query)
        result["table_stats"] = engine.id_table.stats()

    return jsonify(result)


# --- F3: Sort (Bubble Sort & Insertion Sort) ---

@app.route("/api/sort", methods=["GET"])
def api_sort_items():
    algorithm = request.args.get("algorithm", "compare").strip().lower()
    field = request.args.get("field", "name").strip().lower()
    order = request.args.get("order", "asc").strip().lower()
    report_type = request.args.get("type", "").strip().lower()
    status = request.args.get("status", "").strip().lower()

    if field not in ("name", "date"):
        field = "name"
    descending = order == "desc"

    items = engine.items_list.to_list()
    if report_type in ("lost", "found"):
        items = [item for item in items if item["report_type"] == report_type]
    if status in ("active", "recovered"):
        items = [item for item in items if item["status"] == status]

    if algorithm == "bubble":
        return jsonify(bubble_sort(items, field=field, descending=descending))
    elif algorithm == "insertion":
        return jsonify(insertion_sort(items, field=field, descending=descending))
    else:
        return jsonify(compare_sorts(items, field=field, descending=descending))


# --- F4: Match Suggestions (Category Hash Table) ---

@app.route("/api/matches/<item_id>", methods=["GET"])
def api_get_matches(item_id):
    lost_item = engine.id_table.get(item_id.strip().upper())
    if lost_item is None:
        return jsonify({"error": f"Item {item_id} not found."}), 404
    if lost_item["report_type"] != "lost":
        return jsonify({"error": "Match suggestions are generated for LOST items."}), 400

    suggestions = find_matches_for_lost_item(lost_item, engine.category_table)
    return jsonify({
        "lost_item": lost_item,
        "suggestions": suggestions,
        "count": len(suggestions),
        "category_table_stats": engine.category_table.stats(),
        "note": "Suggestions are rule-based hints only and are not proof of ownership.",
    })


# --- F5: Claim Management (FIFO Queue) ---

@app.route("/api/claims", methods=["GET"])
def api_get_claims():
    pending = engine.claim_queue.to_list()
    processed = engine.get_processed_claims()
    return jsonify({
        "pending_claims": pending,
        "pending_count": len(pending),
        "processed_claims": processed,
        "processed_count": len(processed),
    })


@app.route("/api/claims", methods=["POST"])
def api_submit_claim():
    data, json_err = _get_json_dict()
    if json_err:
        return jsonify({"error": json_err}), 400
    item_id = _clean_str(data, "item_id").upper()
    claimant_name = _clean_str(data, "claimant_name")
    contact_info = _clean_str(data, "contact_info")
    proof_description = _clean_str(data, "proof_description")

    if not item_id or not claimant_name or not contact_info or not proof_description:
        return jsonify({"error": "All claim fields are required."}), 400
    if len(claimant_name) > 100 or len(contact_info) > 120 or len(proof_description) > 500:
        return jsonify({"error": "Claim field length limit exceeded."}), 400

    claim, err = engine.submit_claim(item_id, claimant_name, contact_info, proof_description)
    if err:
        status_code = 409 if "duplicate" in err.lower() else 400
        return jsonify({"error": err}), status_code

    return jsonify({
        "message": f"Claim #{claim['claim_id']} added to FIFO queue at position {engine.claim_queue.size()}.",
        "claim": claim,
    }), 201


@app.route("/api/claims/process", methods=["POST"])
def api_process_claim():
    data, json_err = _get_json_dict()
    if json_err:
        return jsonify({"error": json_err}), 400
    pin = _clean_str(data, "reviewer_pin")
    decision = _clean_str(data, "decision").lower()
    reviewer_note = _clean_str(data, "reviewer_note")

    if not _is_authorized_reviewer(pin):
        return jsonify({"error": "Invalid Reviewer PIN. Verification is restricted to authorized reviewers."}), 403
    if len(reviewer_note) > 300:
        return jsonify({"error": "Reviewer note must be 300 characters or fewer."}), 400

    processed, err = engine.process_front_claim(decision, reviewer_note)
    if err:
        return jsonify({"error": err}), 400

    action_text = "approved (item marked as recovered)" if decision == "approved" else "rejected"
    return jsonify({
        "message": f"Front claim #{processed['claim_id']} has been {action_text}.",
        "claim": processed,
    })


# --- F6: Undo Delete (LIFO Stack) ---

@app.route("/api/undo", methods=["GET"])
def api_get_undo_stack():
    items = engine.undo_stack.to_list()
    return jsonify({
        "deleted_items": items,
        "count": len(items),
    })


@app.route("/api/undo", methods=["POST"])
def api_undo_delete():
    restored = engine.undo_last_delete()
    if restored is None:
        return jsonify({"error": "Undo stack is empty. Nothing to restore."}), 400

    return jsonify({
        "message": f"Restored item {restored['id']} ({restored['name']}) from Undo Stack (LIFO).",
        "restored_item": restored,
        "undo_stack_size": engine.undo_stack.size(),
    })


# --- F7: Performance Comparison ---

@app.route("/api/performance", methods=["GET"])
def api_performance():
    report = run_performance_benchmarks(sizes=(50, 100, 500))
    return jsonify(report)


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    debug_mode = os.environ.get("FLASK_DEBUG", "false").lower() == "true"
    app.run(host="0.0.0.0", port=port, debug=debug_mode)
