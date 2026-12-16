/* Pure offline presentation helpers. No DOM, network, clock or data mutation. */
(function (root) {
  "use strict";

  const KEYS = Object.freeze(["yfys-2021", "ndis-therapy-2024"]);
  const CONTROLS = Object.freeze([
    "canonical_promotion_allowed", "staging_import_allowed", "mcp_deployment",
    "independent_human_signoff", "phase4_exit_passed"
  ]);
  const MONTHS = Object.freeze(["Jan", "Feb", "Mar", "Apr", "May", "June", "July", "Aug", "Sept", "Oct", "Nov", "Dec"]);
  const KINDS = Object.freeze({
    request: "Stated request", recommendation: "Recommendation",
    announced_decision: "Announced decision", enacted_rule: "Enacted rule",
    authority_framework: "Authority framework", procedural_notice: "Procedural notice",
    stated_reasoning: "Stated reasoning", analyst_comparison: "Analyst comparison",
    reported_action: "Reported action", version_metadata: "Version metadata",
    context: "Context", official_response: "Documented official response"
  });
  const ROLES = Object.freeze({
    document_date: "Document date", publication_date: "Publication date",
    release_date: "Release date", announced_effective_date: "Announced effective date",
    legal_application_date: "Legal application date", deadline: "Deadline",
    action_date: "Action date", version_start: "Version start", version_end: "Version end",
    entry_date: "Entry date"
  });
  const PERIOD_ORDER = Object.freeze({earlier: 0, decision: 1, overlapping: 2, later: 3, undated: 4});

  function requireValue(condition, message) {
    if (!condition) throw new Error(message);
  }

  function caseKey(c) {
    requireValue(c && typeof c.case_id === "string" && c.case_id.startsWith("local:case:"), "Invalid local case ID");
    const key = c.case_id.slice("local:case:".length);
    requireValue(KEYS.includes(key), "Unsupported case: " + key);
    return key;
  }

  function getCase(bundle, key) {
    requireValue(KEYS.includes(key), "Unsupported case key");
    requireValue(bundle && bundle.version === "0.1.0", "Unsupported bundle version");
    requireValue(Array.isArray(bundle.cases) && bundle.cases.length === KEYS.length, "Both supported cases are required");
    const found = new Map();
    for (const c of bundle.cases) {
      const id = caseKey(c);
      requireValue(!found.has(id), "Duplicate case: " + id);
      requireValue(c.schema_version === "0.1.0" && c.kind === "local_decision_case", "Unsupported case format/version");
      requireValue(c.canonical_record === false && c.controls && CONTROLS.every(k => c.controls[k] === false),
        "Case must retain all local-only controls");
      found.set(id, c);
    }
    requireValue(KEYS.every(id => found.has(id)), "Missing supported case");
    requireValue(Array.isArray(bundle.case_files) && bundle.case_files.length === KEYS.length, "Both source case files are required");
    const paths = new Set();
    for (const file of bundle.case_files) {
      requireValue(file && typeof file.path === "string" && repoHref(file.path) && /^[a-f0-9]{64}$/.test(file.sha256 || ""), "Invalid case file provenance");
      requireValue(!paths.has(file.path), "Duplicate case file");
      paths.add(file.path);
    }
    requireValue(KEYS.every(id => [...paths].some(path => path.endsWith("/" + id + ".case.json"))), "Missing matching case file");
    // Hash bytes are verified by the offline Python builder, not inferred here.
    return found.get(key);
  }

  function leapYear(year) { return year % 4 === 0 && (year % 100 !== 0 || year % 400 === 0); }
  function daysInMonth(year, month) {
    return [31, leapYear(year) ? 29 : 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31][month - 1];
  }
  function calendarNumber(year, month, day) { return year * 10000 + month * 100 + day; }

  function interval(item) {
    if (item == null) return null;
    requireValue(item && typeof item === "object", "Date must be a precision-bearing object");
    if (item.precision === "unknown") {
      requireValue(item.value === null, "Unknown date must remain null");
      return null;
    }
    const pattern = {year: /^\d{4}$/, month: /^\d{4}-\d{2}$/, day: /^\d{4}-\d{2}-\d{2}$/}[item.precision];
    requireValue(pattern && typeof item.value === "string" && pattern.test(item.value), "Date value does not match precision");
    const parts = item.value.split("-").map(Number);
    const year = parts[0], month = parts[1], day = parts[2];
    requireValue(year >= 1 && year <= 9999, "Invalid calendar year");
    if (item.precision === "year") return [calendarNumber(year, 1, 1), calendarNumber(year, 12, 31)];
    requireValue(month >= 1 && month <= 12, "Invalid calendar month");
    const end = daysInMonth(year, month);
    if (item.precision === "month") return [calendarNumber(year, month, 1), calendarNumber(year, month, end)];
    requireValue(day >= 1 && day <= end, "Invalid calendar day");
    const exact = calendarNumber(year, month, day);
    return [exact, exact];
  }

  function formatDate(item) {
    if (!interval(item)) return "Not recorded";
    const [year, month, day] = item.value.split("-");
    if (item.precision === "year") return year;
    if (item.precision === "month") return MONTHS[Number(month) - 1] + " " + year;
    return Number(day) + " " + MONTHS[Number(month) - 1] + " " + year;
  }

  function periodOf(span, start, end) {
    if (!span) return "undated";
    if (span[1] < start) return "earlier";
    if (span[0] > end) return "later";
    if (span[0] >= start && span[1] <= end) return "decision";
    return "overlapping";
  }

  function timelineRows(c) {
    requireValue(c && c.scope && c.scope.decision_window && Array.isArray(c.records), "Invalid timeline case");
    const window = c.scope.decision_window;
    const start = interval({value: window.start, precision: "day"})[0];
    const end = interval({value: window.end, precision: "day"})[1];
    requireValue(start <= end, "Invalid decision window");
    const rows = [];
    for (const record of c.records) {
      requireValue(record && Array.isArray(record.dates), "Record dates must be an array");
      for (const date of record.dates.length ? record.dates : [null]) {
        const span = interval(date);
        rows.push({record, date, index: rows.length, period: periodOf(span, start, end), span});
      }
    }
    // Bounds order imprecise calendar intervals; they are never emitted as event
    // dates. Group order is earlier, decision, overlapping, later, then undated.
    rows.sort((a, b) => PERIOD_ORDER[a.period] - PERIOD_ORDER[b.period] ||
      (a.span && b.span ? a.span[0] - b.span[0] || a.span[1] - b.span[1] : 0) || a.index - b.index);
    return rows.map(({record, date, index, period}) => ({record, date, index, period}));
  }

  function safeExternalURL(value) {
    if (typeof value !== "string" || !/^https:\/\/[^/]/i.test(value) || /[\u0000-\u0020\u007f-\u009f\\]/.test(value)) return null;
    try {
      // Reject encoded controls too: URL parsers otherwise normalise some of
      // these away or defer them to the destination server.
      if (/[\u0000-\u001f\u007f-\u009f]/.test(decodeURIComponent(value))) return null;
      const url = new URL(value);
      return url.protocol === "https:" && url.hostname && !url.username && !url.password ? url.href : null;
    } catch (_) { return null; }
  }

  function repoHref(value) {
    if (typeof value !== "string" || !value.startsWith("power-map/") || /[%\\:?#\u0000-\u001f\u007f-\u009f]/.test(value)) return null;
    const parts = value.split("/");
    if (parts.some(p => !p || p === "." || p === "..")) return null;
    try {
      return "../../../" + parts.map(p => encodeURIComponent(p).replace(/[!'()*]/g,
        character => "%" + character.charCodeAt(0).toString(16).toUpperCase())).join("/");
    } catch (_) { return null; }
  }

  function kindLabel(kind) { return Object.prototype.hasOwnProperty.call(KINDS, kind) ? KINDS[kind] : "Unrecognised record kind"; }
  function recordLabel(record, caseData) {
    requireValue(record && typeof record.statement === "string" && record.statement.trim() &&
      typeof record.id === "string" && record.id && Object.prototype.hasOwnProperty.call(KINDS, record.kind),
    "Record label requires a statement, exact ID and supported kind");
    const normalise = value => value.replace(/\s+/g, " ").trim();
    let subject = normalise(record.statement);
    if (record.kind === "request") {
      requireValue(Array.isArray(record.actor_ids) && caseData && Array.isArray(caseData.actors),
        "Request label requires case-local actor associations");
      const authors = record.actor_ids.map(id => {
        const matches = caseData.actors.filter(actor => actor.id === id);
        requireValue(matches.length === 1 && typeof matches[0].label === "string" && matches[0].label.trim(),
          "Request author must resolve to one case-local actor");
        return normalise(matches[0].label);
      });
      const missing = authors.filter(label => !subject.toLowerCase().includes(label.toLowerCase()));
      if (missing.length) subject = missing.join("; ") + " — " + subject;
    }
    // Plain text only: callers escape for their rendering context. Keep the
    // full statement and its qualifications; add no attribution to analysis.
    return subject + " — " + kindLabel(record.kind) + " — " + record.id;
  }
  function roleLabel(role) { return Object.prototype.hasOwnProperty.call(ROLES, role) ? ROLES[role] : "Unrecognised date role"; }
  function sourceTimingLabel(value) {
    const labels = {decision_period: "Relates to decision period", earlier_framework: "Earlier framework",
      retrospective: "Later retrospective source", metadata_only: "Metadata only"};
    return Object.prototype.hasOwnProperty.call(labels, value) ? labels[value] : "Unrecognised source timing";
  }
  function sourceRoleLabel(value) {
    const labels = {primary_evidence: "Primary evidence", context_only: "Context only", discovery_lead: "Discovery lead"};
    return Object.prototype.hasOwnProperty.call(labels, value) ? labels[value] : "Unrecognised source role";
  }
  const api = {caseKey, getCase, kindLabel, recordLabel, roleLabel, formatDate, timelineRows,
    safeExternalURL, repoHref, sourceTimingLabel, sourceRoleLabel};
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else root.CaseCore = api;
})(globalThis);
