(function () {
  "use strict";
  const model = JSON.parse(document.getElementById("appointments-data").textContent);
  const {filterRows, shortDate, safeExternalURL} = AppointmentsCore;
  const byId = id => document.getElementById(id);
  const bodies = new Map(model.bodies.map(body => [body.entity_id, body]));
  const evidence = new Map(model.evidence.map(item => [item.anchor_id, item]));
  const controls = Object.fromEntries(["search", "body", "role", "time", "date"].map(id => [id, byId(id)]));
  let view = "reviewed", selected = null;

  // Never interpret imported record text as HTML, executable URLs or DOM selectors.
  function node(tag, text, className) {
    const el = document.createElement(tag);
    if (text !== undefined && text !== null) el.textContent = text;
    if (className) el.className = className;
    return el;
  }
  function external(text, url) {
    const safe = safeExternalURL(url);
    if (!safe) return node("span", text + " (unavailable link)");
    const link = node("a", text);
    link.href = safe; link.target = "_blank"; link.rel = "noopener noreferrer";
    return link;
  }
  function noteLink(label, type, id) {
    const folders = {entity: "entities", event: "events", relationship: "relationships"};
    if (!/^(ent|evt|rel)-[a-f0-9]{32}$/.test(id) || !folders[type]) return node("span", label);
    const link = node("a", label);
    link.href = `../../07-obsidian/generated/${folders[type]}/${id}.md`;
    link.target = "_blank"; link.rel = "noopener";
    return link;
  }
  function disclosure(parent, title, fill, open = false) {
    const details = node("details"), content = node("div");
    details.append(node("summary", title), content); details.open = open;
    fill(content); parent.append(details);
  }
  function paragraph(parent, value, className = "detail-text") { parent.append(node("p", value, className)); }
  function evidenceCards(parent, ids, row) {
    for (const id of ids) {
      const item = evidence.get(id), card = node("article", null, "evidence-card");
      card.append(external(item.title + " ↗", item.url));
      paragraph(card, item.publisher + " · " + item.locator);
      if (item.paraphrase) paragraph(card, item.paraphrase);
      const roles = row && row.canonical ? model.record_evidence.filter(link => link.anchor_id === id &&
        [row.canonical.person_id, row.canonical.event_id, row.canonical.relationship_id].includes(link.record_id))
        .map(link => link.record_kind) : [];
      paragraph(card, row && row.held ? "Staged evidence only; this is not a canonical appointment evidence link." :
        "Canonical evidence for: " + (roles.length ? roles.join(", ") : "body arrangement"));
      paragraph(card, `Source registration: ${item.source_review_status} · Capture: ${item.snapshot_status} · Retrieved: ${item.retrieved_at}`);
      if (item.published_at) paragraph(card, "Published: " + item.published_at);
      paragraph(card, item.content_hash || "No archived content hash recorded; reference-only evidence.", "mono");
      paragraph(card, `${item.source_id}\n${item.anchor_id}`, "mono");
      parent.append(card);
    }
  }
  function inspect(row, moveFocus = false) {
    const detail = byId("detail"); detail.replaceChildren();
    if (!row) { paragraph(detail, "No row selected. Change the filters to inspect an appointment."); return; }
    if (selected !== row.row_id) byId("inspector").scrollTop = 0;
    selected = row.row_id;
    for (const button of byId("row-list").children) button.setAttribute("aria-pressed", String(button.dataset.rowId === selected));
    const body = bodies.get(row.body_id);
    const name = node("h3", row.name, "detail-name");
    detail.append(name, node("p", `${row.role} · ${body.name}`, "detail-body"));
    if (row.held) {
      detail.append(node("span", "Held · not canonical", "tag held"));
      paragraph(detail, "No canonical person, appointment event or membership was created for this source row. Dates below are unresolved source values, not usable terms.", "notice held");
    } else {
      detail.append(node("span", "Verified record", "tag"), node("span", "Medium confidence", "tag"), node("span", "Declared MEMBER_OF", "tag"));
      const term = node("div", null, "term-box");
      term.append(node("span", "Reviewed declared term", "label"), node("strong", `${shortDate(row.interval.from)} — ${shortDate(row.interval.to)}`));
      paragraph(term, "Inclusive date matching. Not a guarantee of uninterrupted or future tenure."); detail.append(term);
    }
    detail.append(node("h3", row.held ? "Why this remains held" : "Review reasoning"));
    paragraph(detail, row.research_rationale);
    paragraph(detail, row.review_assessment);
    paragraph(detail, `Review: ${row.review_verdict.replaceAll("_", " ")} · Agent-assisted for P. User authorization is recorded separately.`, "small");
    if (row.release_condition) paragraph(detail, "Release requires: " + row.release_condition, "notice held");

    disclosure(detail, "Original register row — preserved", content => {
      if (row.held) paragraph(content, "Unresolved source values." + (Object.values(row.source.original_interval).some(value => value && value.startsWith("2099-")) ? " A 2099 endpoint is not a validated appointment end date." : " Resolve the conflicting dates before using this as a term."), "small");
      const dl = node("dl", null, "source-cells");
      ["Role", "Name", "Start value", "End value"].forEach((label, i) => dl.append(node("dt", label), node("dd", row.source.cells[i])));
      content.append(dl, external("Directory source ↗", row.source.url));
      paragraph(content, row.source.locator + " · Captured source row " + row.row_number, "small");
      paragraph(content, row.row_id + "\nRow SHA-256: " + row.source.row_sha256, "mono");
    }, row.held || row.review_verdict === "recommend_accept_correction");

    disclosure(detail, `Evidence trail · ${row.evidence_anchor_ids.length} anchors`, content => evidenceCards(content, row.evidence_anchor_ids, row), true);
    disclosure(detail, "Person identity & other reviewed rows", content => {
      paragraph(content, row.identity_rationale);
      if (row.identity_group_assessment) paragraph(content, row.identity_group_assessment);
      content.append(external("Captured Directory profile ↗", row.source.profile_url));
      if (row.held) { paragraph(content, "This is a research identity recommendation, not a canonical identity decision.", "small"); return; }
      const others = model.reviewed_rows.filter(other => other.row_id !== row.row_id && other.canonical.person_id === row.canonical.person_id);
      paragraph(content, others.length ? "Other reviewed rows for this exact canonical person (all terms, outside current filters):" : "No other reviewed rows for this canonical person in this pilot.", "small");
      for (const other of others) {
        const button = node("button", `${other.role} · ${bodies.get(other.body_id).name} · ${shortDate(other.interval.from)} — ${shortDate(other.interval.to)}`, "related");
        button.addEventListener("click", () => { resetControls(); controls.search.value = other.name; selected = other.row_id; refresh(); focusInspector(); });
        content.append(button);
      }
      paragraph(content, "Repeated identity is not a claim of coordination or influence; no overlap calculation is made here.", "small");
    });
    disclosure(detail, "Body arrangement & evidence", content => {
      paragraph(content, body.rationale); paragraph(content, body.review_assessment);
      content.append(noteLink("Open canonical body note", "entity", body.entity_id));
      evidenceCards(content, body.evidence_anchor_ids, null);
    });
    disclosure(detail, row.held ? "Open review queue identifiers" : "Canonical record & review identifiers", content => {
      if (row.canonical) {
        for (const [label, type, id] of [["Person", "entity", row.canonical.person_id], ["Appointment", "event", row.canonical.event_id], ["Membership", "relationship", row.canonical.relationship_id]]) {
          content.append(noteLink(label + " note", type, id)); paragraph(content, id, "mono");
        }
      }
      for (const item of row.staged_items) paragraph(content, `${item.kind} · ${row.held ? "open / held" : "resolved by applied manifest"}\n${item.source_record_id}\n${item.queue_item_id}`, "mono");
    });
    if (moveFocus) focusInspector();
  }
  function focusInspector() {
    byId("inspector").scrollTop = 0;
    byId("inspector-title").focus({preventScroll: true});
    if (window.matchMedia("(max-width: 720px)").matches) byId("inspector").scrollIntoView({block: "start"});
  }
  function refresh() {
    byId("appointments-panel").hidden = false; byId("shared-panel").hidden = true;
    byId("shared-view").setAttribute("aria-pressed", "false");
    document.querySelector(".skip").href = "#results";
    const held = view === "held";
    byId("reviewed-view").setAttribute("aria-pressed", String(!held)); byId("held-view").setAttribute("aria-pressed", String(held));
    byId("view-description").textContent = held ? "Unresolved source rows · excluded from canonical membership" : "Declared membership · evidence-backed · read-only";
    controls.time.disabled = held; controls.date.disabled = held || controls.time.value !== "on";
    byId("date-note").textContent = held ? "Date filtering is disabled for held rows. Search, body and role filters still apply; source dates are not treated as valid terms." : "Dates are reviewed declarations, not guaranteed tenure. Both term endpoints are included.";
    const result = filterRows(model, {view, ...Object.fromEntries(Object.entries(controls).map(([k, el]) => [k, el.value]))});
    byId("filter-error").hidden = !result.error; byId("filter-error").textContent = result.error || "";
    controls.date.setAttribute("aria-invalid", String(Boolean(result.error)));
    const total = held ? model.counts.held_rows : model.counts.reviewed_rows;
    byId("result-count").textContent = result.error ? "Date needed" : `${result.rows.length} of ${total} rows`;
    byId("results-title").textContent = held ? "Held source rows" : "Reviewed appointments";
    byId("empty").hidden = Boolean(result.rows.length || result.error);
    const list = byId("row-list"); list.replaceChildren();
    for (const row of result.rows) {
      const button = node("button", null, "row" + (held ? " held" : ""));
      button.dataset.rowId = row.row_id; button.setAttribute("aria-pressed", "false"); button.setAttribute("aria-controls", "inspector");
      const top = node("span", null, "row-top");
      top.append(node("span", row.name, "row-name"), node("span", held ? "Held" : row.review_verdict === "recommend_accept_correction" ? "Corrected" : row.review_verdict === "recommend_accept_with_caveat" ? "With caveat" : "Reviewed", "row-status" + (held ? " held" : "")));
      button.append(top, node("span", bodies.get(row.body_id).name, "row-body"), node("span", row.role, "row-role"),
        node("span", held ? "Unresolved dates · no canonical appointment" : `${shortDate(row.interval.from)} — ${shortDate(row.interval.to)}`, "row-term"));
      button.addEventListener("click", () => inspect(row, true)); list.append(button);
    }
    const active = result.rows.find(row => row.row_id === selected) || result.rows[0];
    if (!active) selected = null;
    inspect(active);
  }
  function resetControls() {
    for (const id of ["search", "body", "role"]) controls[id].value = "";
    controls.time.value = "all"; controls.date.value = model.provenance.snapshot_date;
  }
  for (const body of model.bodies) { const option = node("option", body.name); option.value = body.entity_id; controls.body.append(option); }
  for (const role of [...new Set([...model.reviewed_rows, ...model.held_rows].map(row => row.role))].sort()) {
    const option = node("option", role); option.value = role; controls.role.append(option);
  }
  for (const [id, control] of Object.entries(controls)) control.addEventListener(id === "search" ? "input" : "change", refresh);
  byId("reviewed-view").addEventListener("click", () => { view = "reviewed"; selected = null; refresh(); });
  byId("held-view").addEventListener("click", () => { view = "held"; selected = null; refresh(); });
  byId("reset").addEventListener("click", () => { resetControls(); selected = null; refresh(); });
  byId("snapshot-date").textContent = shortDate(model.provenance.snapshot_date);
  model.limits.forEach(limit => byId("limits").append(node("li", limit)));
  for (const vacancy of model.vacancies) {
    const body = model.bodies.find(b => b.page_id === vacancy.page_id);
    const p = node("p", `${body.name} · ${vacancy.role_as_reported} · `);
    p.append(external(vacancy.locator + " ↗", vacancy.url)); byId("vacancies").append(p);
  }
  const provenance = byId("provenance");
  paragraph(provenance, "Review actor: assistant for P. Approval: explicit user authorization. The receipt records a completed exact-hash application; this browser grants no new write authority.");
  for (const [key, value] of Object.entries(model.provenance)) paragraph(provenance, `${key}: ${value}`, "mono");
  resetControls(); refresh();
  // Explicit bridge from a derived witness/exclusion to its exact existing row.
  window.AppointmentsBrowser = {openRow(rowId) {
    const row = [...model.reviewed_rows, ...model.held_rows].find(item => item.row_id === rowId);
    if (!row) throw new Error("Backing appointment is outside this frozen cohort");
    view = row.held ? "held" : "reviewed"; resetControls(); controls.search.value = row.name; selected = row.row_id;
    byId("backing-navigation-note").hidden = false;
    byId("backing-navigation-note").textContent = `Opened the exact ${row.held ? "held source" : "backing appointment"} row; incompatible browser filters were cleared. Shared-appointee filters are preserved.`;
    refresh(); focusInspector();
  }};
  for (const control of [...Object.values(controls), byId("reset"), byId("reviewed-view"), byId("held-view")]) {
    control.addEventListener("input", () => { byId("backing-navigation-note").hidden = true; });
    control.addEventListener("click", () => { byId("backing-navigation-note").hidden = true; });
  }
})();
