"""Independent Python results for browser-query agreement checks; stdout only."""
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "power-map/system"))
sys.path.insert(0, str(ROOT / "power-map/system/src"))
from power_map.appointments_overlap import query_inventory, derive_witnesses, query_groups
from tests.test_appointments_overlap import query, synthetic_rows

inventory = json.loads((Path(__file__).resolve().parents[1] / "data/appointments-declared-overlap.v0.1.0.json").read_bytes())
cases = []
queries = [query(), query("2026-01-01", "2026-12-31"), query("2000-01-01"), query(search="Gina"), query(search="john lonsdale")]
for day in ["2022-10-31", "2022-11-01", "2023-07-31", "2023-08-01", "2027-03-20", "2027-03-21", "2027-10-30", "2027-10-31"]:
    queries.append(query(day))
for body in inventory["basis"]["bodies"]:
    queries.append(query(bodies=[body["entity_id"]]))
queries.append(query(bodies=inventory["witnesses"][0]["body_ids"]))
for q in queries:
    response = query_inventory(inventory, q)
    cases.append({"query": q, "expected": {k: response[k] for k in ("groups", "result_counts")}})
specs = [(1, 1, "2026-01-01", "2026-04-30"), (1, 1, "2026-02-01", "2026-05-31"), (1, 2, "2026-04-01", "2026-08-31"), (1, 3, "2026-08-01", "2026-12-31"), (2, 1, "2026-04-01", "2026-08-31"), (2, 2, "2026-04-01", "2026-08-31")]
witnesses = derive_witnesses(*synthetic_rows(inventory["basis"]["reviewed_rows"][0], specs))
synthetic = []
for q in [query("2026-01-01", "2026-12-31"), query("2026-04-01"), query("2026-06-01"), query("2026-08-31"), query("2026-09-01"), query("2026-04-20", "2026-08-10")]:
    groups, counts = query_groups(witnesses, q)
    synthetic.append({"query": q, "expected": {"groups": groups, "result_counts": counts}})
print(json.dumps({"production_cases": cases, "synthetic_witnesses": witnesses, "synthetic_cases": synthetic}))
