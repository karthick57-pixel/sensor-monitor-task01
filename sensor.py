"""Virtual sensor interface (synthetic practice data only). Standard library only."""
import csv, json, math, re, sys
from datetime import datetime

FIELDS = ["sample_id", "timestamp", "sensor", "value", "threshold", "status"]
# sensor: (unit, min, max) -- assumed, see INTERFACE_SPEC.md
SENSORS = {"voltage": ("V", 0, 100), "current": ("A", 0, 100), "temperature": ("degC", -40, 125)}
STATUSES = {"open", "pending", "closed"}


class SensorError(ValueError):
    def __init__(self, code, field):
        super().__init__(f"{code}:{field}")


def _number(raw, field):
    if isinstance(raw, bool):
        raise SensorError("E_TYPE", field)
    try:
        number = float(raw)
    except (TypeError, ValueError):
        raise SensorError("E_TYPE", field)
    if not math.isfinite(number):
        raise SensorError("E_TYPE", field)
    return number


def read_sample(rec, seen=None):
    """Validate one record and return it with unit and alarm. Raises SensorError."""
    for f in FIELDS:
        if rec.get(f) is None or str(rec[f]).strip() == "":
            raise SensorError("E_MISSING", f)
    sid = str(rec["sample_id"])
    if not re.fullmatch(r"SAMPLE-[0-9]{4}", sid):
        raise SensorError("E_FORMAT", "sample_id")
    if seen is not None and sid in seen:
        raise SensorError("E_DUPLICATE", "sample_id")
    try:
        datetime.strptime(str(rec["timestamp"]), "%Y-%m-%dT%H:%M:%SZ")
    except ValueError:
        raise SensorError("E_FORMAT", "timestamp")
    if rec["sensor"] not in SENSORS:
        raise SensorError("E_ENUM", "sensor")
    if rec["status"] not in STATUSES:
        raise SensorError("E_ENUM", "status")
    unit, low, high = SENSORS[rec["sensor"]]
    out = {f: rec[f] for f in FIELDS}
    for f in ("value", "threshold"):
        out[f] = _number(rec[f], f)
        if not low <= out[f] <= high:
            raise SensorError("E_RANGE", f)
    out["unit"] = unit
    out["alarm"] = out["value"] > out["threshold"]
    if seen is not None:
        seen.add(sid)
    return out


def process(records):
    if not records:
        raise SensorError("E_EMPTY", "input")
    good, bad, seen = [], [], set()
    for row, rec in enumerate(records, 1):
        try:
            good.append(read_sample(rec, seen))
        except SensorError as e:
            bad.append({"row": row, "error": str(e)})
    return good, bad


def load(path):
    with open(path, newline="", encoding="utf-8-sig") as f:
        return json.load(f) if path.endswith(".json") else list(csv.DictReader(f))


if __name__ == "__main__":
    src, dst = sys.argv[1], sys.argv[2]
    good, bad = process(load(src))
    with open(dst, "w", newline="") as f:
        w = csv.DictWriter(f, FIELDS + ["unit", "alarm"])
        w.writeheader()
        w.writerows(good)
    print(f"accepted={len(good)} rejected={len(bad)} alarms={sum(r['alarm'] for r in good)}")
    for b in bad:
        print(b)
