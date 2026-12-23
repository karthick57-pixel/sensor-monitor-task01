"""Runs validation cases; writes observed results and a log."""
import csv, platform
from sensor import load, process

base = load("input/practice-data.csv")
row = base[0]

def run(records):
    try:
        good, bad = process(records)
    except ValueError as e:
        return str(e)
    text = f"accepted={len(good)} rejected={len(bad)} alarms={sum(r['alarm'] for r in good)}"
    return text + "".join(f" {b['error']}" for b in bad)

def one(**change):
    return run([{**row, **change}])

def parity():
    return "identical" if process(base) == process(load("input/mock-input.json")) else "different"

CASES = [
    ("T01", "Normal input", "accepted=1 rejected=0 alarms=0", lambda: one()),
    ("T02", "Missing or empty input", "accepted=0 rejected=1 alarms=0 E_MISSING:value", lambda: one(value="")),
    ("T03", "Constraint violation", "accepted=0 rejected=1 alarms=0 E_RANGE:value", lambda: one(value="101")),
    ("T04", "Empty dataset", "E_EMPTY:input", lambda: run([])),
    ("T05", "Value equals threshold", "accepted=1 rejected=0 alarms=0", lambda: one(value="60")),
    ("T06", "Value above threshold", "accepted=1 rejected=0 alarms=1", lambda: one(value="61")),
    ("T07", "Unknown sensor", "accepted=0 rejected=1 alarms=0 E_ENUM:sensor", lambda: one(sensor="humidity")),
    ("T08", "Non-finite value", "accepted=0 rejected=1 alarms=0 E_TYPE:value", lambda: one(value="NaN")),
    ("T09", "Duplicate sample_id", "accepted=1 rejected=1 alarms=0 E_DUPLICATE:sample_id", lambda: run([row, row])),
    ("T10", "CSV and JSON inputs agree", "identical", parity),
]
results = []
for tid, name, expected, fn in CASES:
    observed = fn()
    results.append([tid, name, expected, observed, "PASS" if observed == expected else "FAIL",
                    f"evidence/test_log.txt line {tid}"])
with open("evidence/validation.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["test_id", "test_case", "expected", "observed", "pass_fail", "evidence"])
    w.writerows(results)
log = [f"SYNTHETIC DATA. Python {platform.python_version()}"]
log += [f"{r[0]} {r[4]} | {r[1]} | expected: {r[2]} | observed: {r[3]}" for r in results]
log.append(f"{sum(r[4] == 'PASS' for r in results)}/{len(results)} passed")
open("evidence/test_log.txt", "w").write("\n".join(log) + "\n")
print("\n".join(log))
