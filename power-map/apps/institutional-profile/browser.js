(function () {
  "use strict";
  const model = JSON.parse(document.getElementById("profile-data").textContent);
  const {filterNotices, shortDate, money, safeExternalURL, safeNotePath} = ProfileCore;
  const $ = id => document.getElementById(id);
  function el(tag, text, cls) { const node = document.createElement(tag); if (text != null) node.textContent = text; if (cls) node.className = cls; return node; }
  function p(parent, text, cls = "small") { parent.append(el("p", text, cls)); }
  function external(text, url) { const safe = safeExternalURL(url); if (!safe) return el("span", text + " (link unavailable)"); const a = el("a", text); a.href = safe; a.target = "_blank"; a.rel = "noopener noreferrer"; return a; }
  function note(record, label = "Open canonical note ↗") { const safe = safeNotePath(record.note_path); if (!safe) return el("span", "Canonical note unavailable"); const a = el("a", label, "note-link"); a.href = safe; return a; }
  function details(parent, title, fill) { const d = el("details"), box = el("div"); d.append(el("summary", title), box); fill(box); parent.append(d); return d; }
  function evidence(parent, record, label) {
    const d = details(parent, `${label} · ${record.evidence.length} evidence ${record.evidence.length === 1 ? "anchor" : "anchors"}`, box => {
      p(box, `Canonical ${record.kind} review: ${record.review_status} · Confidence: ${record.confidence}`, "record-meta");
      p(box, record.id, "mono"); box.append(note(record));
      for (const item of record.evidence) {
        const card = el("article", null, "evidence-card"); card.dataset.recordId = record.id; card.dataset.anchorId = item.anchor_id; card.dataset.sourceId = item.source_id;
        card.append(external(item.title + " ↗", item.url));
        p(card, `${item.publisher} · ${item.locator}`); if (item.paraphrase) p(card, item.paraphrase);
        p(card, `Source registration: ${item.source_review_status} · Capture: ${item.snapshot_status}. This anchor is attached to the ${label.toLowerCase()} record, not to every section in this profile.`);
        p(card, `Retrieved: ${item.retrieved_at} · Published: ${item.published_at || "Not recorded"}`);
        p(card, item.content_hash || "No archived content hash recorded.", "mono");
        p(card, `${item.source_id}\n${item.anchor_id}`, "mono"); box.append(card);
      }
    }); d.dataset.evidenceRecord = record.id;
  }
  function entityInfo(parent, entity, label) {
    p(parent, `${entity.type} · ${entity.id}`, "mono");
    for (const id of entity.identifiers) p(parent, `${id.system}: ${id.value} · Valid from ${shortDate(id.valid_from)} · Valid to ${shortDate(id.valid_to)}`, "small");
    if (!entity.identifiers.length) p(parent, "No external identifier recorded for this entity in the frozen snapshot.");
    evidence(parent, entity.record, label);
  }
  $("organisation-name").textContent = model.organisation.name;
  $("organisation-id").textContent = model.organisation.id;
  entityInfo($("identity-content"), model.organisation, "Organisation identity");
  $("reform-name").textContent = model.historical_reform.reform.name;
  for (const row of model.historical_reform.relationships) {
    const card = el("article", null, "record-card"); card.dataset.relationshipId = row.record.id;
    card.append(el("span", row.assertion_type + " relationship", "tag"), el("h3", `${row.predicate} → ${row.object.name}`));
    p(card, `Valid from ${shortDate(row.valid_from)} · ${row.valid_to ? "Recorded end " + shortDate(row.valid_to) : "No recorded end—not confirmation of current validity"}`, "role-dates");
    const list = el("ul"); row.functions.forEach(text => list.append(el("li", text))); card.append(list);
    p(card, `Subject: ${row.subject_id}\nObject: ${row.object.id}`, "mono"); card.append(note(row.object.record, "Open target entity note ↗"));
    evidence(card, row.record, "Reform relationship"); $("reform-roles").append(card);
  }
  for (const row of model.historical_reform.events) {
    const card = el("article", null, "record-card"); card.dataset.eventId = row.record.id;
    card.append(el("span", row.event_type.replaceAll("_", " "), "tag"), el("h3", row.name));
    p(card, `Event date: ${shortDate(row.event_date)} · Event end: ${shortDate(row.event_end_date)}`, "event-dates");
    p(card, row.description); p(card, `Recorded APRA participation: ${row.roles.map(r => r.replaceAll("_", " ")).join("; ")}`);
    evidence(card, row.record, "Historical event"); $("reform-events").append(card);
  }

  let selected = null;
  function inspect(row, focus = false) {
    const box = $("notice-detail"); box.replaceChildren();
    if (!row) { p(box, "Choose a matching notice to inspect its records and evidence."); return; }
    selected = row.notice_id;
    for (const button of $("notice-list").children) button.setAttribute("aria-pressed", String(button.dataset.noticeId === selected));
    box.dataset.noticeId = row.notice_id;
    box.append(el("h4", row.notice_id, "detail-name")); p(box, row.supplier.name, "supplier-name");
    p(box, row.description); p(box, row.category);
    p(box, "Reported notice value · AUD", "detail-label"); p(box, money(row.reported_value_aud), "detail-value"); p(box, model.procurement.value_semantics);
    p(box, `Contract dates: ${shortDate(row.start_date)} — ${shortDate(row.end_date)}`, "notice-dates");
    p(box, `Publish date: ${shortDate(row.publish_date)} · ${row.standing_offer_id} · Source row ${row.source_row}`);
    p(box, `Contracting organisation: ${row.agency_id}\nSupplier: ${row.supplier.id}`, "mono");
    box.append(note(row.supplier.record, "Open supplier identity note ↗"));
    evidence(box, row.event_record, "Contract-notice event"); evidence(box, row.relationship_record, "Contractual relationship"); evidence(box, row.supplier.record, "Supplier identity");
    if (focus) { $("notice-inspector-title").focus({preventScroll: true}); $("notice-inspector").scrollIntoView({block: "start"}); }
  }
  function refresh() {
    const rows = filterNotices(model.procurement.notices, $("notice-search").value), box = $("notice-list"); box.replaceChildren();
    $("notice-count").textContent = `${rows.length} of 10 notices · 10 relationships in full selection`;
    $("notice-empty").hidden = rows.length !== 0; $("notice-detail").removeAttribute("data-notice-id");
    for (const row of rows) {
      const button = el("button", null, "notice-row"); button.dataset.noticeId = row.notice_id; button.setAttribute("aria-pressed", "false"); button.setAttribute("aria-controls", "notice-inspector");
      button.append(el("strong", row.notice_id), el("span", row.supplier.name), el("span", row.description), el("span", `${shortDate(row.start_date)} — ${shortDate(row.end_date)}`));
      button.addEventListener("click", () => inspect(row, true)); box.append(button);
    }
    inspect(rows.find(r => r.notice_id === selected) || rows[0]);
  }
  $("notice-search").addEventListener("input", refresh);
  $("clear-search").addEventListener("click", () => { $("notice-search").value = ""; selected = null; refresh(); });
  refresh();
  $("positions-message").textContent = model.positions_2026.message;
  $("positions-reform-id").textContent = `Selected reform: ${model.positions_2026.reform_id}`;
  const context = model.board_review_context;
  p($("board-context"), context.body.id, "mono"); p($("board-context"), context.rationale);
  p($("board-context"), `Agent-assisted P assessment: ${context.review_assessment}`);
  const reviewLink = el("a", "Read the preserved body-review record ↗"); reviewLink.href = "../../09-appointments-interlocks/review/outputs/p-review.2026-10-01/p-review.json"; $("board-context").append(reviewLink);
  evidence($("board-context"), context.body.record, "Separate body identity");
  for (const row of context.rows) {
    const card = el("article", null, "record-card"); card.id = row.row_id; card.dataset.rowId = row.row_id; card.tabIndex = -1;
    const jump = el("a", row.person.name); jump.href = "#" + row.row_id;
    jump.addEventListener("click", () => card.focus({preventScroll: true})); $("board-row-links").append(jump);
    card.append(el("h3", row.person.name), el("span", row.role, "tag context-tag"));
    p(card, `Reviewed declared term: ${shortDate(row.term.from)} — ${shortDate(row.term.to)}`, "appointment-term");
    p(card, row.review_assessment); p(card, row.research_rationale); p(card, row.row_id, "mono");
    card.append(note(row.event_record, "Open exact appointment note ↗"));
    details(card, "Original source row & identity reasoning", box => {
      const dl = el("dl", null, "source-cells"); ["Role", "Name", "Start value", "End value"].forEach((label, i) => dl.append(el("dt", label), el("dd", row.source_cells[i]))); box.append(dl);
      box.append(external("Original Directory source ↗", row.source_url)); p(box, `${row.source_locator}\nRow SHA-256: ${row.source_row_sha256}`, "mono"); p(box, row.identity_rationale);
    });
    evidence(card, row.person.record, "Person identity"); evidence(card, row.event_record, "Appointment event"); evidence(card, row.membership_record, "Declared membership");
    $("board-rows").append(card);
  }
  model.limits.forEach(text => $("limits-list").append(el("li", text)));
  const excluded = model.exclusions;
  $("exclusions").textContent = `Outside this profile: ${excluded.held_appointment_rows} held appointment rows (${excluded.held_appointment_queue_items} open review items), ${excluded.vacancies} captured vacancies and ${excluded.procurement_open_source_records} procurement source/review items. All ${excluded.total_existing_open_review_items} existing open review items remain unchanged. No Treasury identities were combined and no RBA or parent records were created.`;
  for (const [key, value] of Object.entries(model.provenance)) {
    if (key === "source_fingerprints") for (const item of value) p($("provenance"), `${item.key}: ${item.path}\nSHA-256: ${item.sha256}`, "mono");
    else p($("provenance"), `${key}: ${value}`, "mono");
  }
})();
