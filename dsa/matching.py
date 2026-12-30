"""
F4: Identify potential matches using a category Hash Table and simple rules.
Found items are indexed by normalized category in a custom HashTable.
When checking a lost item, candidates are fetched from that category bucket
and filtered using name similarity, location similarity, and date proximity.
"""

from datetime import datetime
from dsa.hash_table import normalize_text

STOP_WORDS = {"the", "a", "an", "of", "in", "on", "at", "with", "my", "and", "for", "to"}


def _tokenize(text):
    """Split normalized text into meaningful words for simple rule matching."""
    words = normalize_text(text).replace("-", " ").replace("/", " ").split()
    return {w for w in words if len(w) >= 2 and w not in STOP_WORDS}


def _parse_date(date_str):
    try:
        return datetime.strptime(str(date_str).strip(), "%Y-%m-%d").date()
    except (ValueError, TypeError):
        return None


def find_matches_for_lost_item(lost_item, category_hash_table):
    """
    Look up found-item candidates from the category hash table and evaluate
    simple matching rules. Returns matches sorted by score (highest first),
    each with clear reasons explaining why it was suggested.
    """
    category_key = normalize_text(lost_item.get("category", ""))
    candidates = category_hash_table.get(category_key)

    if not candidates:
        return []

    lost_name_norm = normalize_text(lost_item.get("name", ""))
    lost_name_words = _tokenize(lost_item.get("name", ""))
    lost_loc_norm = normalize_text(lost_item.get("location", ""))
    lost_loc_words = _tokenize(lost_item.get("location", ""))
    lost_date = _parse_date(lost_item.get("date"))

    suggestions = []

    for found in candidates:
        # Skip recovered/returned items and only match against active found items
        if found.get("report_type") != "found" or found.get("status") != "active":
            continue

        reasons = []
        score = 0

        # Rule 1: Category match (guaranteed by Hash Table bucket lookup)
        reasons.append(f"Same category ({found.get('category')})")
        score += 1

        # Rule 2: Name similarity
        found_name_norm = normalize_text(found.get("name", ""))
        found_name_words = _tokenize(found.get("name", ""))
        common_name_words = sorted(lost_name_words.intersection(found_name_words))

        if lost_name_norm and lost_name_norm == found_name_norm:
            reasons.append("Exact same item name")
            score += 4
        elif lost_name_norm and (lost_name_norm in found_name_norm or found_name_norm in lost_name_norm):
            reasons.append("Very similar item name")
            score += 3
        elif common_name_words:
            reasons.append("Shared name word(s): " + ", ".join(common_name_words))
            score += 2

        # Rule 3: Location similarity
        found_loc_norm = normalize_text(found.get("location", ""))
        found_loc_words = _tokenize(found.get("location", ""))
        common_loc_words = sorted(lost_loc_words.intersection(found_loc_words))

        if lost_loc_norm and lost_loc_norm == found_loc_norm:
            reasons.append(f"Same location ({found.get('location')})")
            score += 3
        elif common_loc_words:
            reasons.append("Nearby/similar location word(s): " + ", ".join(common_loc_words))
            score += 2

        # Rule 4: Date proximity (found date on/after lost date, within 7 days)
        found_date = _parse_date(found.get("date"))
        if lost_date and found_date:
            diff_days = (found_date - lost_date).days
            if diff_days == 0:
                reasons.append("Found on the same date")
                score += 2
            elif 1 <= diff_days <= 3:
                reasons.append(f"Found {diff_days} day(s) after lost date")
                score += 2
            elif 4 <= diff_days <= 7:
                reasons.append(f"Found {diff_days} day(s) after lost date")
                score += 1
            elif -2 <= diff_days < 0:
                reasons.append("Reported around the same date")
                score += 1

        # Only suggest if at least one rule beyond category matched
        if score >= 3:
            suggestions.append({
                "found_item": dict(found),
                "score": score,
                "reasons": reasons,
            })

    # Simple bubble-style sort (small candidate list) by score descending
    for i in range(len(suggestions)):
        for j in range(0, len(suggestions) - i - 1):
            if suggestions[j]["score"] < suggestions[j + 1]["score"]:
                suggestions[j], suggestions[j + 1] = suggestions[j + 1], suggestions[j]

    return suggestions
