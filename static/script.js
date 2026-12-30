/*
 * CampusFind - Frontend JavaScript (Vanilla JS)
 * Connects the simple HTML forms and tables to the Flask REST API.
 */

// Escape user-provided text before inserting into innerHTML
function escapeHtml(value) {
    if (value === null || value === undefined) return "";
    return String(value)
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/"/g, "&quot;")
        .replace(/'/g, "&#39;");
}

function showMessage(text, isError) {
    const box = document.getElementById("message-box");
    box.textContent = text;
    box.className = "message-box " + (isError ? "message-error" : "message-success");
    box.style.display = "block";
    window.scrollTo(0, 0);
}

function hideMessage() {
    document.getElementById("message-box").style.display = "none";
}

function tagHtml(text) {
    const safeCls = String(text || "").toLowerCase().replace(/[^a-z0-9_-]/g, "");
    return '<span class="tag tag-' + safeCls + '">' + escapeHtml(text) + "</span>";
}

function getTodayDate() {
    const d = new Date();
    const yyyy = d.getFullYear();
    const mm = String(d.getMonth() + 1).padStart(2, "0");
    const dd = String(d.getDate()).padStart(2, "0");
    return yyyy + "-" + mm + "-" + dd;
}

// Navigation between sidebar sections
function showSection(sectionId, optionValue) {
    hideMessage();
    const sections = document.querySelectorAll(".page-section");
    sections.forEach(sec => sec.classList.remove("active"));

    const target = document.getElementById("section-" + sectionId);
    if (target) {
        target.classList.add("active");
    }

    const links = document.querySelectorAll(".nav-link");
    links.forEach(link => {
        link.classList.toggle("active", link.dataset.section === sectionId);
    });

    if (window.location.hash !== "#" + sectionId) {
        window.location.hash = sectionId;
    }

    // Load fresh data when visiting each section
    if (sectionId === "home") loadDashboard();
    if (sectionId === "view-items") loadAllItems();
    if (sectionId === "matches") loadLostItemsDropdown();
    if (sectionId === "claims") loadClaimsPage(optionValue);
    if (sectionId === "undo") loadUndoStack();
}

// --- 1. HOME / DASHBOARD ---
async function loadDashboard() {
    try {
        const res = await fetch("/api/dashboard");
        const data = await res.json();
        if (!res.ok) {
            showMessage(data.error || "Failed to load dashboard data.", true);
            return;
        }

        document.getElementById("stat-total").textContent = data.total_items;
        document.getElementById("stat-lost").textContent = data.lost_items;
        document.getElementById("stat-found").textContent = data.found_items;
        document.getElementById("stat-recovered").textContent = data.recovered_items;
        document.getElementById("stat-pending-claims").textContent = data.pending_claims;
        document.getElementById("stat-undo-count").textContent = data.undo_stack_size;

        const tbody = document.getElementById("recent-items-body");
        if (!data.recent_items || data.recent_items.length === 0) {
            tbody.innerHTML = '<tr><td colspan="7" class="empty-cell">No items reported yet.</td></tr>';
            return;
        }

        tbody.innerHTML = data.recent_items.map(item => `
            <tr>
                <td>${escapeHtml(item.id)}</td>
                <td>${escapeHtml(item.name)}</td>
                <td>${escapeHtml(item.category)}</td>
                <td>${escapeHtml(item.location)}</td>
                <td>${escapeHtml(item.date)}</td>
                <td>${tagHtml(item.report_type)}</td>
                <td>${tagHtml(item.status)}</td>
            </tr>
        `).join("");
    } catch (err) {
        showMessage("Failed to load dashboard data.", true);
    }
}

// --- 2 & 3. REPORT LOST / FOUND ITEM ---
async function submitNewItem(reportType, formData, formEl) {
    try {
        const res = await fetch("/api/items", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(formData),
        });
        const data = await res.json();
        if (!res.ok) {
            showMessage(data.error || "Could not add item.", true);
            return;
        }

        showMessage(data.message, false);
        formEl.reset();
        document.getElementById(reportType + "-date").value = getTodayDate();

        // Display automatic F4 match suggestions when reporting a lost item
        if (reportType === "lost") {
            const box = document.getElementById("lost-match-result");
            if (data.suggestions && data.suggestions.length > 0) {
                const rows = data.suggestions.map(s => `
                    <tr>
                        <td>${escapeHtml(s.found_item.id)}</td>
                        <td>${escapeHtml(s.found_item.name)}</td>
                        <td>${escapeHtml(s.found_item.location)}</td>
                        <td>${escapeHtml(s.found_item.date)}</td>
                        <td>${s.reasons.map(r => escapeHtml(r)).join("; ")}</td>
                        <td>${s.score}</td>
                    </tr>
                `).join("");
                box.innerHTML = `
                    <h3>Potential Matches Found (${data.suggestions.length})</h3>
                    <p class="small-note">Suggestions are rule-based hints only and are not proof of ownership.</p>
                    <div class="table-wrap">
                        <table class="data-table">
                            <thead>
                                <tr><th>Found ID</th><th>Name</th><th>Location</th><th>Date</th><th>Reasons</th><th>Score</th></tr>
                            </thead>
                            <tbody>${rows}</tbody>
                        </table>
                    </div>
                `;
            } else {
                box.innerHTML = `
                    <h3>Potential Matches</h3>
                    <p class="small-note">No matching found items were detected for <strong>${escapeHtml(data.item.id)}</strong> right now.</p>
                `;
            }
            box.style.display = "block";
        }
    } catch (err) {
        showMessage("Network error while submitting report.", true);
    }
}

// --- 4. VIEW ALL ITEMS & SORTING (F1 + F3) ---
let currentItemsCache = [];

async function loadAllItems() {
    const type = document.getElementById("filter-type").value;
    const status = document.getElementById("filter-status").value;
    const field = document.getElementById("sort-field").value;
    const order = document.getElementById("sort-order").value;
    const algo = document.getElementById("sort-algo").value;
    const compareBox = document.getElementById("sort-comparison-box");

    try {
        let items = [];
        if (algo === "none") {
            const params = new URLSearchParams();
            if (type) params.set("type", type);
            if (status) params.set("status", status);
            const res = await fetch("/api/items?" + params.toString());
            const data = await res.json();
            if (!res.ok) {
                showMessage(data.error || "Failed to load items.", true);
                return;
            }
            items = data.items || [];
            compareBox.style.display = "none";
        } else {
            const params = new URLSearchParams({
                algorithm: algo,
                field: field,
                order: order,
            });
            if (type) params.set("type", type);
            if (status) params.set("status", status);
            const res = await fetch("/api/sort?" + params.toString());
            const data = await res.json();
            if (!res.ok) {
                showMessage(data.error || "Failed to sort items.", true);
                return;
            }
            items = data.results || [];
            renderSortComparison(data, algo);
        }

        currentItemsCache = items;
        renderItemsTable(items);
    } catch (err) {
        showMessage("Failed to load items.", true);
    }
}

function renderSortComparison(data, algo) {
    const box = document.getElementById("sort-comparison-box");
    if (algo === "compare") {
        const b = data.bubble_sort;
        const ins = data.insertion_sort;
        box.innerHTML = `
            <h3>Sort Algorithm Comparison (n = ${data.input_size}, by ${escapeHtml(data.field)}, ${escapeHtml(data.order)})</h3>
            <table class="data-table">
                <thead>
                    <tr>
                        <th>Algorithm</th>
                        <th>Comparisons</th>
                        <th>Swaps / Shifts</th>
                        <th>Time (ms)</th>
                        <th>Time Complexity</th>
                        <th>Space Complexity</th>
                    </tr>
                </thead>
                <tbody>
                    <tr>
                        <td>Bubble Sort</td>
                        <td>${b.comparisons}</td>
                        <td>${b.moves} (${escapeHtml(b.move_label)})</td>
                        <td>${b.time_ms}</td>
                        <td>${escapeHtml(b.time_complexity)}</td>
                        <td>${escapeHtml(b.space_complexity)}</td>
                    </tr>
                    <tr>
                        <td>Insertion Sort</td>
                        <td>${ins.comparisons}</td>
                        <td>${ins.moves} (${escapeHtml(ins.move_label)})</td>
                        <td>${ins.time_ms}</td>
                        <td>${escapeHtml(ins.time_complexity)}</td>
                        <td>${escapeHtml(ins.space_complexity)}</td>
                    </tr>
                </tbody>
            </table>
            <p class="small-note">Sorted outputs identical: <strong>${data.outputs_match ? "Yes" : "No"}</strong></p>
        `;
    } else {
        box.innerHTML = `
            <strong>${escapeHtml(data.algorithm)}</strong> completed on <strong>${data.input_size}</strong> items
            (by ${escapeHtml(data.field)}, ${escapeHtml(data.order)}) &mdash;
            Comparisons: <strong>${data.comparisons}</strong> |
            ${escapeHtml(data.move_label)}: <strong>${data.moves}</strong> |
            Time: <strong>${data.time_ms} ms</strong> |
            Complexity: ${escapeHtml(data.time_complexity)}
        `;
    }
    box.style.display = "block";
}

function renderItemsTable(items) {
    const tbody = document.getElementById("all-items-body");
    if (!items || items.length === 0) {
        tbody.innerHTML = '<tr><td colspan="9" class="empty-cell">No items match the selected filter.</td></tr>';
        return;
    }

    tbody.innerHTML = items.map(item => {
        const canClaim = item.report_type === "found" && item.status === "active";
        const claimBtn = canClaim
            ? `<button class="btn btn-purple btn-small" onclick="openClaimForItem('${escapeHtml(item.id)}')">Claim</button>`
            : "";
        return `
            <tr>
                <td>${escapeHtml(item.id)}</td>
                <td>${escapeHtml(item.name)}</td>
                <td>${escapeHtml(item.category)}</td>
                <td>${escapeHtml(item.description)}</td>
                <td>${escapeHtml(item.location)}</td>
                <td>${escapeHtml(item.date)}</td>
                <td>${tagHtml(item.report_type)}</td>
                <td>${tagHtml(item.status)}</td>
                <td>
                    <button class="btn btn-secondary btn-small" onclick="openEditItem('${escapeHtml(item.id)}')">Edit</button>
                    ${claimBtn}
                    <button class="btn btn-danger btn-small" onclick="deleteItemRecord('${escapeHtml(item.id)}')">Delete</button>
                </td>
            </tr>
        `;
    }).join("");
}

function openEditItem(itemId) {
    const item = currentItemsCache.find(i => i.id === itemId);
    if (!item) return;

    document.getElementById("edit-item-id-label").textContent = item.id;
    document.getElementById("edit-id").value = item.id;
    document.getElementById("edit-name").value = item.name;
    document.getElementById("edit-category").value = item.category;
    document.getElementById("edit-location").value = item.location;
    document.getElementById("edit-date").value = item.date;
    document.getElementById("edit-type").value = item.report_type;
    document.getElementById("edit-status").value = item.status;
    document.getElementById("edit-description").value = item.description || "";
    document.getElementById("edit-item-panel").style.display = "block";
    document.getElementById("edit-item-panel").scrollIntoView();
}

async function deleteItemRecord(itemId) {
    const pinInput = document.getElementById("delete-reviewer-pin");
    const pin = pinInput ? pinInput.value.trim() : "";
    if (!pin) {
        showMessage("Please enter the Reviewer PIN above the table before deleting an item.", true);
        if (pinInput) pinInput.focus();
        return;
    }
    if (!confirm("Delete item " + itemId + "? It will be saved on the Undo Stack (LIFO).")) {
        return;
    }
    try {
        const res = await fetch("/api/items/" + encodeURIComponent(itemId), {
            method: "DELETE",
            headers: { "X-Reviewer-Pin": pin },
        });
        const data = await res.json();
        if (!res.ok) {
            showMessage(data.error || "Failed to delete item.", true);
            return;
        }
        // Close edit panel if the deleted item was currently open for editing
        if (document.getElementById("edit-id").value === itemId) {
            document.getElementById("edit-item-panel").style.display = "none";
        }
        showMessage(data.message, false);
        loadAllItems();
    } catch (err) {
        showMessage("Error deleting item.", true);
    }
}

function openClaimForItem(itemId) {
    showSection("claims", itemId);
}

// --- 5. SEARCH ITEMS (F2) ---
function renderSearchTable(results, emptyText) {
    const tbody = document.getElementById("search-results-body");
    if (!results || results.length === 0) {
        tbody.innerHTML = '<tr><td colspan="8" class="empty-cell">' + escapeHtml(emptyText) + "</td></tr>";
        return;
    }
    tbody.innerHTML = results.map(item => `
        <tr>
            <td>${escapeHtml(item.id)}</td>
            <td>${escapeHtml(item.name)}</td>
            <td>${escapeHtml(item.category)}</td>
            <td>${escapeHtml(item.description)}</td>
            <td>${escapeHtml(item.location)}</td>
            <td>${escapeHtml(item.date)}</td>
            <td>${tagHtml(item.report_type)}</td>
            <td>${tagHtml(item.status)}</td>
        </tr>
    `).join("");
}

async function runLinearSearch(event) {
    event.preventDefault();
    const name = document.getElementById("linear-name").value.trim();
    const category = document.getElementById("linear-category").value;
    const params = new URLSearchParams({ name, category });

    try {
        const res = await fetch("/api/search/linear?" + params.toString());
        const data = await res.json();
        if (!res.ok) {
            showMessage(data.error || "Linear search failed.", true);
            return;
        }

        const metrics = document.getElementById("search-metrics");
        metrics.innerHTML = `
            <strong>${escapeHtml(data.algorithm)}</strong> &mdash;
            Matches Found: <strong>${data.count}</strong> |
            Records Scanned: <strong>${data.input_size}</strong> |
            Comparisons: <strong>${data.comparisons}</strong> |
            Time: <strong>${data.time_ms} ms</strong> |
            Complexity: ${escapeHtml(data.time_complexity)}
        `;
        metrics.style.display = "block";
        renderSearchTable(data.results, "No matching items found using Linear Search.");
    } catch (err) {
        showMessage("Linear search failed.", true);
    }
}

async function runHashSearch(event) {
    event.preventDefault();
    const by = document.getElementById("hash-by").value;
    const q = document.getElementById("hash-query").value.trim();
    if (!q) return;

    try {
        const params = new URLSearchParams({ by, q });
        const res = await fetch("/api/search/hash?" + params.toString());
        const data = await res.json();
        if (!res.ok) {
            showMessage(data.error || "Hash lookup error.", true);
            return;
        }

        const metrics = document.getElementById("search-metrics");
        const statusText = data.found ? "Key Found" : "Missing Key (Not Found)";
        const collisionText = data.collision_in_bucket ? "Yes (handled by chaining)" : "No";
        metrics.innerHTML = `
            <strong>${escapeHtml(data.algorithm)}</strong> &mdash;
            Result: <strong>${statusText}</strong> (${data.count} item(s)) |
            Bucket Index: <strong>${data.bucket_index}</strong> (chain length: ${data.bucket_length}) |
            Collision in Bucket: <strong>${collisionText}</strong> |
            Probes: <strong>${data.comparisons}</strong> |
            Time: <strong>${data.time_ms} ms</strong> |
            Table Load Factor: ${data.table_stats.load_factor} |
            Total Collisions in Table: ${data.table_stats.total_collisions}
        `;
        metrics.style.display = "block";
        renderSearchTable(data.results, "Key '" + q + "' not found in the Hash Table.");
    } catch (err) {
        showMessage("Hash lookup failed.", true);
    }
}

// --- 6. MATCH SUGGESTIONS (F4) ---
async function loadLostItemsDropdown() {
    try {
        const res = await fetch("/api/items?type=lost");
        const data = await res.json();
        const select = document.getElementById("match-lost-select");
        const items = data.items || [];

        select.innerHTML = '<option value="">-- Choose a Lost Item --</option>' +
            items.map(i => {
                const statusSuffix = i.status === "recovered" ? " [recovered]" : "";
                return `<option value="${escapeHtml(i.id)}">${escapeHtml(i.id)} - ${escapeHtml(i.name)} (${escapeHtml(i.category)}, ${escapeHtml(i.location)})${statusSuffix}</option>`;
            }).join("");
    } catch (err) {
        showMessage("Could not load lost items.", true);
    }
}

async function runFindMatches(event) {
    event.preventDefault();
    const itemId = document.getElementById("match-lost-select").value;
    if (!itemId) return;

    try {
        const res = await fetch("/api/matches/" + encodeURIComponent(itemId));
        const data = await res.json();
        if (!res.ok) {
            showMessage(data.error || "Could not compute matches.", true);
            return;
        }

        const lost = data.lost_item;
        const summary = document.getElementById("match-lost-summary");
        summary.innerHTML = `
            <strong>Selected Lost Item:</strong> ${escapeHtml(lost.id)} &mdash;
            ${escapeHtml(lost.name)} | Category: ${escapeHtml(lost.category)} |
            Location: ${escapeHtml(lost.location)} | Date: ${escapeHtml(lost.date)}
        `;
        summary.style.display = "block";

        const tbody = document.getElementById("match-results-body");
        if (!data.suggestions || data.suggestions.length === 0) {
            tbody.innerHTML = '<tr><td colspan="8" class="empty-cell">No matching found items were detected for this lost item.</td></tr>';
            return;
        }

        tbody.innerHTML = data.suggestions.map(s => {
            const f = s.found_item;
            const reasonsHtml = '<ul class="reasons-list">' +
                s.reasons.map(r => `<li>${escapeHtml(r)}</li>`).join("") +
                "</ul>";
            return `
                <tr>
                    <td>${escapeHtml(f.id)}</td>
                    <td>${escapeHtml(f.name)}</td>
                    <td>${escapeHtml(f.category)}</td>
                    <td>${escapeHtml(f.location)}</td>
                    <td>${escapeHtml(f.date)}</td>
                    <td>${reasonsHtml}</td>
                    <td><strong>${s.score}</strong></td>
                    <td><button class="btn btn-primary btn-small" onclick="openClaimForItem('${escapeHtml(f.id)}')">Submit Claim</button></td>
                </tr>
            `;
        }).join("");
    } catch (err) {
        showMessage("Failed to load match suggestions.", true);
    }
}

// --- 7. CLAIMS (F5 FIFO Queue) ---
async function loadClaimsPage(preselectItemId) {
    try {
        // Populate dropdown with active FOUND items
        const itemsRes = await fetch("/api/items?type=found&status=active");
        const itemsData = await itemsRes.json();
        const select = document.getElementById("claim-item-select");
        const desiredVal = preselectItemId || select.value;
        select.innerHTML = '<option value="">-- Select Active Found Item --</option>' +
            (itemsData.items || []).map(i =>
                `<option value="${escapeHtml(i.id)}">${escapeHtml(i.id)} - ${escapeHtml(i.name)} (${escapeHtml(i.location)})</option>`
            ).join("");
        if (desiredVal && Array.from(select.options).some(o => o.value === desiredVal)) {
            select.value = desiredVal;
        }

        // Load FIFO pending queue & processed history
        const claimsRes = await fetch("/api/claims");
        const claimsData = await claimsRes.json();
        if (!claimsRes.ok) {
            showMessage(claimsData.error || "Failed to load claims data.", true);
            return;
        }

        const pendingBody = document.getElementById("pending-claims-body");
        if (!claimsData.pending_claims || claimsData.pending_claims.length === 0) {
            pendingBody.innerHTML = '<tr><td colspan="8" class="empty-cell">Claim queue is empty. No pending claims.</td></tr>';
        } else {
            pendingBody.innerHTML = claimsData.pending_claims.map((c, idx) => {
                const isFront = idx === 0;
                const actionHtml = isFront
                    ? `<button class="btn btn-success btn-small" onclick="reviewFrontClaim('approved')">Approve</button>
                       <button class="btn btn-danger btn-small" onclick="reviewFrontClaim('rejected')">Reject</button>`
                    : '<span class="small-note">Waiting in FIFO queue</span>';
                const posLabel = isFront ? `${c.queue_position} (Front)` : c.queue_position;
                return `
                    <tr class="${isFront ? "highlight-row" : ""}">
                        <td><strong>${escapeHtml(posLabel)}</strong></td>
                        <td>#${c.claim_id}</td>
                        <td>${escapeHtml(c.item_id)}</td>
                        <td>${escapeHtml(c.item_name)}</td>
                        <td>${escapeHtml(c.claimant_name)}<br><span class="small-note">${escapeHtml(c.contact_info)}</span></td>
                        <td>${escapeHtml(c.proof_description)}</td>
                        <td>${escapeHtml(c.created_at)}</td>
                        <td>${actionHtml}</td>
                    </tr>
                `;
            }).join("");
        }

        const processedBody = document.getElementById("processed-claims-body");
        if (!claimsData.processed_claims || claimsData.processed_claims.length === 0) {
            processedBody.innerHTML = '<tr><td colspan="7" class="empty-cell">No processed claims yet.</td></tr>';
        } else {
            processedBody.innerHTML = claimsData.processed_claims.map(c => `
                <tr>
                    <td>#${c.claim_id}</td>
                    <td>${escapeHtml(c.item_id)}</td>
                    <td>${escapeHtml(c.item_name)}</td>
                    <td>${escapeHtml(c.claimant_name)}</td>
                    <td>${tagHtml(c.status)}</td>
                    <td>${escapeHtml(c.reviewer_note || "-")}</td>
                    <td>${escapeHtml(c.reviewed_at || "-")}</td>
                </tr>
            `).join("");
        }
    } catch (err) {
        showMessage("Failed to load claims data.", true);
    }
}

async function submitClaimRequest(event) {
    event.preventDefault();
    const payload = {
        item_id: document.getElementById("claim-item-select").value,
        claimant_name: document.getElementById("claimant-name").value.trim(),
        contact_info: document.getElementById("claimant-contact").value.trim(),
        proof_description: document.getElementById("claim-proof").value.trim(),
    };
    try {
        const res = await fetch("/api/claims", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(payload),
        });
        const data = await res.json();
        if (!res.ok) {
            showMessage(data.error || "Could not submit claim.", true);
            return;
        }
        showMessage(data.message, false);
        document.getElementById("form-submit-claim").reset();
        loadClaimsPage();
    } catch (err) {
        showMessage("Error submitting claim.", true);
    }
}

async function reviewFrontClaim(decision) {
    const pin = document.getElementById("reviewer-pin").value.trim();
    const note = document.getElementById("reviewer-note").value.trim();
    if (!pin) {
        showMessage("Please enter the Reviewer PIN to approve or reject a claim.", true);
        return;
    }
    try {
        const res = await fetch("/api/claims/process", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({
                reviewer_pin: pin,
                decision: decision,
                reviewer_note: note,
            }),
        });
        const data = await res.json();
        if (!res.ok) {
            showMessage(data.error || "Could not process claim.", true);
            return;
        }
        showMessage(data.message, false);
        document.getElementById("reviewer-note").value = "";
        loadClaimsPage();
    } catch (err) {
        showMessage("Error processing claim.", true);
    }
}

// --- 8. UNDO DELETE (F6 LIFO Stack) ---
async function loadUndoStack() {
    try {
        const res = await fetch("/api/undo");
        const data = await res.json();
        if (!res.ok) {
            showMessage(data.error || "Failed to load undo stack.", true);
            return;
        }
        document.getElementById("undo-stack-size").textContent = data.count;

        const tbody = document.getElementById("undo-stack-body");
        if (!data.deleted_items || data.deleted_items.length === 0) {
            tbody.innerHTML = '<tr><td colspan="9" class="empty-cell">Undo stack is empty. Delete an item to see LIFO behavior.</td></tr>';
            return;
        }

        tbody.innerHTML = data.deleted_items.map((item, idx) => {
            const isTop = idx === 0;
            const posText = isTop ? `${item.stack_position} (Top)` : item.stack_position;
            return `
                <tr class="${isTop ? "highlight-row" : ""}">
                    <td><strong>${escapeHtml(posText)}</strong></td>
                    <td>${escapeHtml(item.id)}</td>
                    <td>${escapeHtml(item.name)}</td>
                    <td>${escapeHtml(item.category)}</td>
                    <td>${escapeHtml(item.location)}</td>
                    <td>${escapeHtml(item.date)}</td>
                    <td>${tagHtml(item.report_type)}</td>
                    <td>${tagHtml(item.status)}</td>
                    <td>${escapeHtml(item.deleted_at || "-")}</td>
                </tr>
            `;
        }).join("");
    } catch (err) {
        showMessage("Failed to load undo stack.", true);
    }
}

async function performUndoDelete() {
    try {
        const res = await fetch("/api/undo", { method: "POST" });
        const data = await res.json();
        if (!res.ok) {
            showMessage(data.error || "Undo stack is empty.", true);
            return;
        }
        showMessage(data.message, false);
        loadUndoStack();
    } catch (err) {
        showMessage("Error restoring item.", true);
    }
}

// --- 9. PERFORMANCE ANALYSIS (F7) ---
async function runPerformanceBenchmark() {
    const status = document.getElementById("benchmark-status");
    status.textContent = "Running benchmark on 50, 100, and 500 synthetic records...";
    try {
        const res = await fetch("/api/performance");
        const data = await res.json();
        if (!res.ok) {
            status.textContent = "Benchmark failed.";
            showMessage(data.error || "Failed to run performance benchmark.", true);
            return;
        }

        document.getElementById("bench-search-body").innerHTML = data.search_comparison.map(r => `
            <tr>
                <td><strong>${r.size}</strong></td>
                <td>${escapeHtml(r.target_id)}</td>
                <td>${r.linear_comparisons}</td>
                <td>${r.linear_time_ms}</td>
                <td>${r.linear_unsuccessful_comparisons}</td>
                <td>${r.hash_comparisons}</td>
                <td>${r.hash_time_ms}</td>
                <td>${r.hash_collisions}</td>
            </tr>
        `).join("");

        document.getElementById("bench-sort-name-body").innerHTML = data.sort_by_name.map(r => `
            <tr>
                <td><strong>${r.size}</strong></td>
                <td>${r.bubble_comparisons}</td>
                <td>${r.bubble_swaps}</td>
                <td>${r.bubble_time_ms}</td>
                <td>${r.insertion_comparisons}</td>
                <td>${r.insertion_shifts}</td>
                <td>${r.insertion_time_ms}</td>
                <td>${r.outputs_match ? "Yes" : "No"}</td>
            </tr>
        `).join("");

        document.getElementById("bench-sort-date-body").innerHTML = data.sort_by_date.map(r => `
            <tr>
                <td><strong>${r.size}</strong></td>
                <td>${r.bubble_comparisons}</td>
                <td>${r.bubble_swaps}</td>
                <td>${r.bubble_time_ms}</td>
                <td>${r.insertion_comparisons}</td>
                <td>${r.insertion_shifts}</td>
                <td>${r.insertion_time_ms}</td>
                <td>${r.outputs_match ? "Yes" : "No"}</td>
            </tr>
        `).join("");

        document.getElementById("complexity-ref-body").innerHTML = data.complexity_summary.map(c => `
            <tr>
                <td><strong>${escapeHtml(c.module)}</strong></td>
                <td>${escapeHtml(c.operation)}</td>
                <td>${escapeHtml(c.best)}</td>
                <td>${escapeHtml(c.average)}</td>
                <td>${escapeHtml(c.worst)}</td>
                <td>${escapeHtml(c.space)}</td>
            </tr>
        `).join("");

        status.textContent = "Benchmark completed successfully.";
    } catch (err) {
        status.textContent = "Benchmark failed.";
        showMessage("Failed to run performance benchmark.", true);
    }
}

// --- Initialization ---
document.addEventListener("DOMContentLoaded", () => {
    // Default date inputs to today (use defaultValue so Reset restores today's date)
    const today = getTodayDate();
    const lostDateInput = document.getElementById("lost-date");
    const foundDateInput = document.getElementById("found-date");
    lostDateInput.defaultValue = today;
    lostDateInput.value = today;
    foundDateInput.defaultValue = today;
    foundDateInput.value = today;

    // Clear stale match suggestions when resetting Report Lost form
    document.getElementById("form-report-lost").addEventListener("reset", () => {
        document.getElementById("lost-match-result").style.display = "none";
    });

    // Sidebar click handlers
    document.querySelectorAll(".nav-link").forEach(link => {
        link.addEventListener("click", event => {
            event.preventDefault();
            showSection(link.dataset.section);
        });
    });

    // Report Lost form
    document.getElementById("form-report-lost").addEventListener("submit", event => {
        event.preventDefault();
        submitNewItem("lost", {
            name: document.getElementById("lost-name").value.trim(),
            category: document.getElementById("lost-category").value,
            location: document.getElementById("lost-location").value,
            date: document.getElementById("lost-date").value,
            description: document.getElementById("lost-description").value.trim(),
            report_type: "lost",
        }, event.target);
    });

    // Report Found form
    document.getElementById("form-report-found").addEventListener("submit", event => {
        event.preventDefault();
        submitNewItem("found", {
            name: document.getElementById("found-name").value.trim(),
            category: document.getElementById("found-category").value,
            location: document.getElementById("found-location").value,
            date: document.getElementById("found-date").value,
            description: document.getElementById("found-description").value.trim(),
            report_type: "found",
        }, event.target);
    });

    // Filter & sort apply button
    document.getElementById("btn-apply-sort").addEventListener("click", loadAllItems);

    // Edit item save & cancel
    document.getElementById("form-edit-item").addEventListener("submit", async event => {
        event.preventDefault();
        const id = document.getElementById("edit-id").value;
        const payload = {
            name: document.getElementById("edit-name").value.trim(),
            category: document.getElementById("edit-category").value,
            location: document.getElementById("edit-location").value.trim(),
            date: document.getElementById("edit-date").value,
            report_type: document.getElementById("edit-type").value,
            status: document.getElementById("edit-status").value,
            description: document.getElementById("edit-description").value.trim(),
        };
        try {
            const res = await fetch("/api/items/" + encodeURIComponent(id), {
                method: "PUT",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(payload),
            });
            const data = await res.json();
            if (!res.ok) {
                showMessage(data.error || "Update failed.", true);
                return;
            }
            document.getElementById("edit-item-panel").style.display = "none";
            showMessage(data.message, false);
            loadAllItems();
        } catch (err) {
            showMessage("Error updating item.", true);
        }
    });

    document.getElementById("btn-cancel-edit").addEventListener("click", () => {
        document.getElementById("edit-item-panel").style.display = "none";
    });

    // Search forms
    document.getElementById("form-linear-search").addEventListener("submit", runLinearSearch);
    document.getElementById("form-hash-search").addEventListener("submit", runHashSearch);

    // Match form
    document.getElementById("form-match").addEventListener("submit", runFindMatches);

    // Claims form
    document.getElementById("form-submit-claim").addEventListener("submit", submitClaimRequest);

    // Undo button
    document.getElementById("btn-undo-delete").addEventListener("click", performUndoDelete);

    // Performance benchmark button
    document.getElementById("btn-run-benchmark").addEventListener("click", runPerformanceBenchmark);

    // Restore section from URL hash or default to home
    const validSections = [
        "home", "report-lost", "report-found", "view-items",
        "search", "matches", "claims", "undo", "performance", "about",
    ];
    const hash = window.location.hash.replace("#", "");
    showSection(validSections.includes(hash) ? hash : "home");

    window.addEventListener("hashchange", () => {
        const newHash = window.location.hash.replace("#", "");
        showSection(validSections.includes(newHash) ? newHash : "home");
    });
});
