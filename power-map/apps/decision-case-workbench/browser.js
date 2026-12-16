/* Case-local, read-only reader. All research strings enter DOM as text. */
(() => {
  "use strict";
  const C = globalThis.CaseCore, $ = id => document.getElementById(id);
  const bundle = JSON.parse($("case-data").textContent);
  let current = null, maps = {}, selection = null, history = [], readingOrigin = null;
  const human = value => String(value).replaceAll("_", " ");
  const day = value => C.formatDate({value, precision: "day"});
  function add(parent, ...children) {
    for (const child of children.flat()) if (child != null) parent.append(child, document.createTextNode("\n"));
    return parent;
  }
  function el(tag, className, ...children) {
    const node = document.createElement(tag);
    if (className) node.className = className;
    return add(node, ...children);
  }
  const p = (text, className) => el("p", className, text);
  function list(values, className) { return el("ul", className, values.map(v => el("li", "", v))); }
  function link(label, href, className) {
    if (!href) return el("span", className, label + " (link unavailable)");
    const a = el("a", className, label);
    a.setAttribute("href", href);
    if (href.startsWith("https:")) { a.target = "_blank"; a.rel = "noopener noreferrer"; }
    return a;
  }
  function inspectButton(type, id, label, className = "link-button") {
    const b = el("button", className, label);
    b.type = "button";
    b.dataset["inspect" + type[0].toUpperCase() + type.slice(1)] = id;
    b.dataset[type + "Id"] = id;
    return b;
  }
  function buttons(type, ids) {
    return el("div", type === "record" ? "button-links record-links" : "button-links", ids.map(id => inspectButton(type, id,
      type === "record" ? C.recordLabel(maps.records[id], current) : type === "source" ? `${id} · ${maps.sources[id].title}` : type === "actor" ? maps.actors[id].label : human(id))));
  }
  function status(value) {
    const badge = el("span", "status", human(value)); badge.dataset.status = value; return badge;
  }
  function originNode(origin) {
    const input = current.inputs.find(i => i.id === origin.input_id);
    return p(input ? [link("Original research row", C.repoHref(input.path)), `JSON pointer: ${origin.pointer}`] : "Original input not found", "origin");
  }
  function dateFacts(dates, print = false, subject = "record") {
    if (!dates.length) return p(subject === "source" ? "No source-level date recorded in this case." : "No date established for this record. It remains in the undated group.", print ? "print-small" : "small");
    return dates.map(d => el("div", "date-fact",
      el("strong", "", `${C.roleLabel(d.role)}: ${C.formatDate(d)}${d.precision === "month" || d.precision === "year" ? ` (${d.precision} precision)` : ""}`),
      p(d.basis, print ? "print-small" : "small"), p(`Source: ${d.source_id}`, print ? "print-small" : "small")));
  }
  function inspectionFacts(source) {
    const m = source.metadata, result = [];
    for (const key of ["mode", "access_state", "read_scope", "accessed_on", "inspection_date", "text_inspected",
      "visual_check_completed", "visual_verification", "full_document_read", "pages_visually_checked", "selected_pages", "printed_pages",
      "underlying_records_read", "original_july_content_verified", "date_caveat", "date_limit"])
      if (Object.hasOwn(m, key)) result.push(`${human(key)}: ${Array.isArray(m[key]) ? m[key].join(", ") : String(m[key])}`);
    return result;
  }
  function sourceCaution(source) {
    const m = source.metadata;
    return [C.sourceTimingLabel(source.temporal_use),
      m.visual_check_completed === false || m.visual_verification === false ? "PDF visual verification not completed." : "",
      m.underlying_records_read === false ? "Underlying records unread; discovery metadata only." : "",
      m.original_july_content_verified === false ? "Original July content not verified." : ""].filter(Boolean).join(" · ");
  }
  function evidenceNodes(anchors, print = false) {
    return anchors.map(a => {
      const s = maps.sources[a.source_id], node = el("div", print ? "print-evidence" : "evidence-anchor");
      node.dataset.sourceId = a.source_id;
      add(node, print ? p(`${a.source_id} · ${human(a.role)} · ${s.title}`, "print-small") :
        inspectButton("source", a.source_id, `${a.source_id} · ${s.title}`),
      p(`Evidence role: ${human(a.role)}. Locators: ${a.locators.join("; ")}`, print ? "print-small" : "small"),
      p(sourceCaution(s), print ? "print-small" : "small"));
      return node;
    });
  }
  function sourceLinks(source, print = false) {
    const nodes = [];
    if (source.metadata.url) nodes.push(link(print ? source.metadata.url : "Open source reference ↗", C.safeExternalURL(source.metadata.url), print ? "print-link" : ""));
    if (source.asset_path) nodes.push(link(print ? "Existing local archive: " + source.asset_path : "Open existing local archive", C.repoHref(source.asset_path), print ? "print-link" : ""));
    return nodes;
  }
  function resetInspector() {
    selection = null; history = []; readingOrigin = null;
    const shell = $("inspector");
    for (const type of ["record", "source", "gap", "actor"]) delete shell.dataset[type + "Id"];
    shell.dataset.inspectorType = "empty";
    $("inspector-title").textContent = "Choose something to inspect";
    $("inspector-body").replaceChildren(p("Choose a record, source, actor or gap. Its exact evidence, dates and limits will appear here."));
    $("inspector-back").hidden = true;
    $("inspector-clear").disabled = true;
  }
  function inspect(type, id, remember = true) {
    const collection = {record: "records", source: "sources", gap: "gaps", actor: "actors"}[type];
    const row = collection && maps[collection][id];
    if (!row) return;
    if (remember && selection) history.push(selection);
    selection = {type, id};
    const shell = $("inspector"), body = $("inspector-body");
    for (const t of ["record", "source", "gap", "actor"]) delete shell.dataset[t + "Id"];
    shell.dataset.inspectorType = type; shell.dataset[type + "Id"] = id;
    body.replaceChildren();
    $("inspector-back").hidden = history.length === 0;
    $("inspector-clear").disabled = false;
    if (type === "record") {
      $("inspector-title").textContent = `${id} · ${C.kindLabel(row.kind)}`;
      add(body, p(row.statement, "record-statement"), el("h3", "", "Limits on this statement"), list(row.limits, "record-limits"),
        el("h3", "", "Dates and their meaning"), dateFacts(row.dates), el("h3", "", "Source anchors"), evidenceNodes(row.evidence));
      if (row.actor_ids.length) add(body, el("h3", "", "Actors in this record"), buttons("actor", row.actor_ids));
      if (row.mechanism_ids.length) add(body, el("h3", "", "Mechanisms"), list(row.mechanism_ids.map(i => `${maps.mechanisms[i].label}: ${maps.mechanisms[i].limit}`)));
      if (row.gap_ids.length) add(body, el("h3", "", "Related gaps"), buttons("gap", row.gap_ids));
      if (row.metrics) add(body, el("h3", "", "Original reported fields"), p("Units, nulls and boolean limits are preserved. These fields are not a recipient census."), el("pre", "", JSON.stringify(row.metrics, null, 2)));
      add(body, originNode(row.origin));
    } else if (type === "source") {
      $("inspector-title").textContent = `${id} · ${row.title}`;
      add(body, p(`Role: ${C.sourceRoleLabel(row.role)}. Historical use: ${human(row.temporal_use)}.`),
        p(`Publication at the decision cutoff (${current.scope.decision_window.end}): ${human(row.availability_at_decision_end)}.`, "notice"),
        p("Inspection scope and access limits apply to each use of this source. Readability is not redistribution clearance."),
        sourceLinks(row), el("h3", "", "Source dates"), dateFacts(row.dates, false, "source"),
        el("h3", "", "Access and inspection"), list(inspectionFacts(row)),
        originNode(row.origin));
      const details = el("details", "", el("summary", "", "Full original source metadata"), el("pre", "", JSON.stringify(row.metadata, null, 2)));
      add(body, details);
    } else if (type === "gap") {
      $("inspector-title").textContent = human(id);
      add(body, status(row.status), p(row.description), el("h3", "", "Boundary"), p(row.boundary),
        el("h3", "", "Evidence still needed"), p(row.next_evidence || "No specific next source has been recorded for this gap."));
      if (row.lead_source_ids.length) add(body, el("h3", "", "Leads, not resolved evidence"), buttons("source", row.lead_source_ids));
      add(body, originNode(row.origin));
    } else {
      $("inspector-title").textContent = row.label;
      add(body, el("span", "tag", human(row.kind)), p(row.role), p(row.limit, "notice"),
        p(row.canonical_ref ? `Existing canonical reference only: ${row.canonical_ref}` : "Case-local source label. No canonical identity assignment."),
        el("h3", "", "Role evidence"), evidenceNodes(row.evidence));
      const records = current.records.filter(r => r.actor_ids.includes(id)).map(r => r.id);
      if (records.length) add(body, el("h3", "", "Records using this actor"), buttons("record", records));
    }
    $("inspector-title").focus({preventScroll: true});
    shell.scrollTop = 0;
    if (window.innerWidth <= 900) shell.scrollIntoView({block: "start", behavior: "instant"});
  }
  function renderQuestions() {
    $("questions").replaceChildren(...current.questions.map(q => {
      const card = el("article", "question-card", el("h3", "", `${q.id}. ${q.question}`), status(q.status),
        p(q.answer, "question-answer"), p(`Scope: ${q.scope}`, "scope-note"));
      card.dataset.questionId = q.id;
      if (q.record_ids.length) add(card, p("Inspect supporting records", "small"), buttons("record", q.record_ids));
      if (q.source_ids.length) add(card, p("Inspect sources", "small"), buttons("source", q.source_ids));
      if (q.gap_ids.length) add(card, p("Unresolved", "small"), buttons("gap", q.gap_ids));
      add(card, el("details", "", el("summary", "", "Original research status"), p(q.original_status, "mono"), originNode(q.origin)));
      return card;
    }));
  }
  function renderTimeline() {
    const kind = $("timeline-kind").value;
    const rows = C.timelineRows(current).filter(x => kind === "all" || x.record.kind === kind);
    const periods = {earlier: "Before the decision window", decision: "Within the decision window", overlapping: "Partial date overlaps a window boundary", later: "After the decision window", undated: "No established date"};
    $("timeline").replaceChildren();
    for (const [period, heading] of Object.entries(periods)) {
      const group = rows.filter(x => x.period === period);
      if (!group.length) continue;
      const ol = el("ol", "");
      for (const {record: r, date: d} of group) {
        const li = el("li", "timeline-row");
        li.dataset.recordId = r.id; li.dataset.period = period; li.dataset.dateRole = d ? d.role : "undated"; li.dataset.dateValue = d?.value || "";
        const when = el("div", "timeline-date", el("strong", "", C.formatDate(d)), el("span", "", d ? C.roleLabel(d.role) : "Undated record"));
        const body = el("div", "timeline-body", inspectButton("record", r.id, C.recordLabel(r, current)),
          p(d ? d.basis : "No record date is established. This is not evidence of no activity.", "basis"));
        const timing = [...new Set(r.evidence.map(a => C.sourceTimingLabel(maps.sources[a.source_id].temporal_use)))].join("; ");
        add(body, p(`Source timing: ${timing}. Inspect the record for its limits.`, "basis"));
        add(li, when, body); add(ol, li);
      }
      add($("timeline"), el("section", "timeline-group", el("h3", "", heading), ol));
    }
    if (!rows.length) add($("timeline"), p("No records of this kind in the selected case. This is not evidence of absence elsewhere.", "empty"));
    $("timeline-status").textContent = `${rows.length} date entries across ${new Set(rows.map(x => x.record.id)).size} records. Multiple dates can belong to one record.`;
  }
  function comparisonCard(cmp, print = false) {
    const card = el("article", print ? "comparison-card print-comparison" : "comparison-card");
    card.dataset.comparisonId = cmp.id;
    add(card, el("h3", "", `Comparison ${current.comparisons.indexOf(cmp) + 1}`));
    const grid = el("div", print ? "" : "comparison-grid");
    for (const [stage, title, ids] of [
      ["request", "Stated request", cmp.request_record_ids], ["recommendation", "Review recommendation", cmp.recommendation_record_ids],
      ["response", "Documented individual response", cmp.documented_response.record_ids], ["outcome", "Documented outcome", cmp.outcome_record_ids]]) {
      const cell = el("div", print ? "" : "comparison-stage", el("h4", "", title)); cell.dataset.stage = stage;
      if (!ids.length) add(cell, p(stage === "response" ? "Not established. No individual official response is documented here." : "Not recorded in this bounded case.", print ? "print-small" : "small"));
      for (const id of ids) {
        const r = maps.records[id];
        if (stage === "request") {
          const authors = el("div", "request-authors", p("Request by", print ? "print-small" : "small"));
          if (!r.actor_ids.length) add(authors, p("Not attributed in this case.", print ? "print-small" : "small"));
          else if (print) add(authors, p(r.actor_ids.map(actorId => maps.actors[actorId].label).join("; "), "print-small"));
          else add(authors, buttons("actor", r.actor_ids));
          add(cell, authors);
        }
        if (print) add(cell, p(`${id} · ${C.kindLabel(r.kind)}. See record and source anchors below.`, "print-small"));
        else add(cell, el("span", "tag", C.kindLabel(r.kind)), p(r.statement), inspectButton("record", id, `Inspect ${id}`));
      }
      if (stage === "response" && !print) add(cell, buttons("gap", cmp.documented_response.gap_ids));
      add(grid, cell);
    }
    const analysis = maps.records[cmp.comparison_record_id];
    add(card, grid, el("div", "comparison-analysis", el("strong", "", "Analyst comparison"), p(analysis.statement),
      p("Causal influence not established.", print ? "print-small" : "small"),
      print ? p(`Limits: ${analysis.limits.join(" ")}`, "print-small") : list(analysis.limits, "small"),
      print ? null : inspectButton("record", analysis.id, "Inspect the comparison evidence")));
    return card;
  }
  function renderIndexes() {
    $("actors-list").replaceChildren(...current.actors.map(a => {
      const b = inspectButton("actor", a.id, [], "actor-button"); add(b, el("strong", "", a.label), el("span", "", `${human(a.kind)} · ${a.role}`)); return b;
    }));
    $("mechanisms-list").replaceChildren(...current.mechanisms.map(m => el("article", "mechanism", el("h3", "", m.label), p(m.limit), buttons("record", m.record_ids))));
    $("sources-list").replaceChildren(...current.sources.map(s => {
      const b = inspectButton("source", s.id, [], "source-button"); add(b, el("strong", "", `${s.id} · ${s.title}`), el("span", "", `${C.sourceRoleLabel(s.role)} · ${C.sourceTimingLabel(s.temporal_use)}`)); return b;
    }));
    $("gaps-list").replaceChildren(...current.gaps.map(g => {
      const b = inspectButton("gap", g.id, [], "gap-button"); add(b, el("strong", "", g.description), el("span", "", human(g.status))); return b;
    }));
    $("records-list").replaceChildren(...current.records.map(r => inspectButton("record", r.id, C.recordLabel(r, current), "record-button")));
  }
  function renderScope() {
    const target = $("scope-content"); target.replaceChildren();
    add(target, p(`${current.scope.jurisdiction} · ${current.scope.subject}`), el("h3", "", "Included"), list(current.scope.included),
      el("h3", "", "Excluded or unresolved"), list(current.scope.excluded), el("h3", "", "Counter-evidence coverage"), p(current.counter_evidence.note),
      el("h3", "", "Pinned research inputs"));
    for (const input of current.inputs) add(target, el("div", "provenance-item", link(input.id, C.repoHref(input.path)), p(input.purpose), p(input.sha256, "mono")));
    add(target, el("h3", "", "Existing canonical references only"));
    if (!current.canonical_references.length) add(target, p("None assigned in this case."));
    for (const ref of current.canonical_references) {
      const input = current.inputs.find(i => i.id === ref.input_id);
      add(target, p([ref.id, link("Pinned record", C.repoHref(input.path)), `${ref.pointer} · reference only`], "provenance-item"));
    }
    const file = bundle.case_files.find(f => f.path.endsWith(`/${C.caseKey(current)}.case.json`));
    add(target, el("h3", "", "Complete local case"), link("Open case JSON", C.repoHref(file.path)), p(file.sha256, "mono"));
  }
  function printSources() {
    return current.sources.map(s => el("section", "print-source", el("h3", "", `${s.id} · ${s.title}`),
      p(`Role: ${C.sourceRoleLabel(s.role)}. Historical use: ${human(s.temporal_use)}. Publication at cutoff: ${human(s.availability_at_decision_end)}.`, "print-small"),
      sourceLinks(s, true), dateFacts(s.dates, true, "source"), ...inspectionFacts(s).map(v => p(v, "print-small"))));
  }
  function renderPrint() {
    const target = $("print-brief"); target.replaceChildren(); target.dataset.caseId = current.case_id;
    add(target, el("h1", "", current.title), p("Decision Case Workbench - local research brief and evidence appendix"),
      p(`Research recorded ${day(current.recorded_on)}. Decision window ${day(current.scope.decision_window.start)} to ${day(current.scope.decision_window.end)}.`, "print-small"),
      p(`${current.scope.jurisdiction}. ${current.scope.subject}`),
      p("This brief includes the complete selected case, independent of screen filters. Requests, recommendations, announcements, rules and reported actions are distinct. Causal influence is not established. This is historical research, not current advice or canonical approval.", "print-warning"),
      p(`Included: ${current.scope.included.join("; ")}.`, "print-small"), p(`Excluded or unresolved: ${current.scope.excluded.join("; ")}.`, "print-small"),
      el("h2", "", "Six questions"));
    for (const q of current.questions) add(target, el("section", "print-question", el("h3", "", `${q.id}. ${q.question}`),
      p(`Status: ${human(q.status)}. Scope: ${q.scope}`, "print-small"), p(q.answer),
      p(`Record references: ${q.record_ids.join(", ") || "none"}. Source references: ${q.source_ids.join(", ") || "see records"}. Gaps: ${q.gap_ids.map(human).join("; ") || "none recorded"}.`, "print-small")));
    add(target, el("h2", "print-section", "Requests and outcomes"), current.comparisons.map(c => comparisonCard(c, true)),
      el("h2", "print-section", "Records and their evidence"), p("Source locators are listed with each record. Original source access and inspection limits appear in the source appendix. Dates retain their original roles and precision.", "print-small"));
    for (const r of current.records) {
      const section = el("section", "print-record", el("h3", "", `${r.id} · ${C.kindLabel(r.kind)}`), p(r.statement),
        p(`Limits: ${r.limits.join(" ")}`), dateFacts(r.dates, true), evidenceNodes(r.evidence, true));
      section.dataset.recordId = r.id;
      if (r.metrics) add(section, p("Original reported fields and units", "print-label"), el("pre", "", JSON.stringify(r.metrics, null, 2)));
      add(target, section);
    }
    add(target, el("h2", "print-section", "Actors and institutional mechanisms"));
    for (const a of current.actors) add(target, el("section", "print-actor", el("h3", "", `${a.label} · ${human(a.kind)}`),
      p(a.role), p(a.limit, "print-small"), p(a.canonical_ref ? `Existing canonical reference only: ${a.canonical_ref}` : "Case-local source label; no canonical identity assignment.", "print-small"), evidenceNodes(a.evidence, true)));
    for (const m of current.mechanisms) add(target, el("section", "print-mechanism", el("h3", "", m.label), p(m.limit), p(`Records: ${m.record_ids.join(", ")}`, "print-small")));
    add(target, el("h2", "print-section", "Unresolved research gaps"));
    for (const g of current.gaps) add(target, el("section", "print-gap", el("h3", "", human(g.id)), p(`Status: ${human(g.status)}`, "print-small"),
      p(g.description), p(g.boundary), g.next_evidence ? p(`Next evidence: ${g.next_evidence}`) : null));
    add(target, p(current.counter_evidence.note), el("h2", "print-section", "Source appendix"), printSources(),
      el("h2", "", "Provenance and review boundaries"), p("No new source archives or reuse clearance. Canonical records are unchanged; MCP deployment remains paused. Assistant checks are not independent human sign-off. Phase 4 remains open."));
    for (const input of current.inputs) add(target, p([link(input.path, C.repoHref(input.path)), `SHA-256: ${input.sha256}`], "print-small"));
  }
  function render(key) {
    try {
      current = C.getCase(bundle, key);
      maps = Object.fromEntries(["records", "sources", "actors", "gaps", "mechanisms"].map(k => [k, Object.fromEntries(current[k].map(r => [r.id, r]))]));
      resetInspector();
      $("case-content").hidden = false; $("case-content").dataset.caseId = current.case_id;
      $("selection-error").hidden = true; $("case-select").value = key; $("print-button").disabled = false;
      $("case-title").textContent = current.title; $("case-subject").textContent = current.scope.subject;
      $("case-window").textContent = `${day(current.scope.decision_window.start)} – ${day(current.scope.decision_window.end)}`;
      $("case-asof").textContent = `Research recorded ${day(current.recorded_on)} · ${current.scope.jurisdiction}`;
      $("case-status").textContent = "Selected case loaded. Selection and filters stay in this session only; no records are changed.";
      const option = el("option", "", "All record kinds"); option.value = "all";
      $("timeline-kind").replaceChildren(option, ...[...new Set(current.records.map(r => r.kind))].map(k => { const o = el("option", "", C.kindLabel(k)); o.value = k; return o; }));
      $("timeline-kind").value = "all";
      renderQuestions(); renderTimeline(); $("comparisons").replaceChildren(...current.comparisons.map(c => comparisonCard(c)));
      renderIndexes(); renderScope(); renderPrint();
    } catch (error) {
      current = null; maps = {}; resetInspector(); $("case-content").hidden = true; delete $("case-content").dataset.caseId;
      for (const id of ["questions", "timeline", "comparisons", "actors-list", "mechanisms-list", "sources-list", "gaps-list", "records-list", "scope-content", "print-brief"]) $(id).replaceChildren();
      delete $("print-brief").dataset.caseId;
      $("print-button").disabled = true; $("case-select").value = "";
      $("selection-error").textContent = "This case could not be loaded. Choose one of the two supported cases. " + error.message;
      $("selection-error").hidden = false; $("case-status").textContent = "No case selected.";
    }
  }
  document.addEventListener("click", event => {
    const b = event.target.closest("button");
    if (!b || !current) return;
    for (const type of ["record", "source", "gap", "actor"]) {
      const id = b.dataset["inspect" + type[0].toUpperCase() + type.slice(1)];
      if (id) {
        // Keep the external reading position through every nested inspector hop.
        if (!$("inspector").contains(b)) readingOrigin = b;
        inspect(type, id);
        break;
      }
    }
  });
  $("case-select").addEventListener("change", e => render(e.target.value));
  $("timeline-kind").addEventListener("change", () => { if (current) renderTimeline(); });
  $("inspector-back").addEventListener("click", () => { const previous = history.pop(); if (previous) inspect(previous.type, previous.id, false); });
  $("inspector-clear").addEventListener("click", () => {
    const origin = readingOrigin;
    resetInspector();
    const target = origin?.isConnected ? origin : $("case-select");
    target.focus({preventScroll: true});
    target.scrollIntoView({block: "center", behavior: "instant"});
  });
  $("print-button").addEventListener("click", () => { if (current) window.print(); });
  render(new URLSearchParams(window.location.search).get("case") ?? "yfys-2021");
})();
