# Virtual sensor interface specification v1.0

Simulated sensor monitor. All data is synthetic.

## Input record
CSV (header row, UTF-8) or a JSON array of objects. All fields are required.

| Field | Type | Unit | Rule |
|---|---|---|---|
| sample_id | string | none | `SAMPLE-` plus 4 digits, unique within a file |
| timestamp | string | UTC | `YYYY-MM-DDTHH:MM:SSZ` |
| sensor | enum | none | `voltage`, `current`, `temperature` |
| value | finite number | set by sensor | within the sensor's range |
| threshold | finite number | same as value | within the sensor's range |
| status | enum | none | `open`, `pending`, `closed` |

## Units and ranges (assumed; not given in the supplied files)

| sensor | Unit | Code unit string | Valid range (inclusive) |
|---|---|---|---|
| voltage | volt | `V` | 0 to 100 |
| current | ampere | `A` | 0 to 100 |
| temperature | degree Celsius | `degC` | -40 to 125 |

## Functions (`src/sensor.py`)
- `read_sample(record, seen=None) -> dict`: validates one record; raises `SensorError`.
- `process(records) -> (accepted, rejected)`: validates a list. A bad row is reported and does not stop the others.
- `load(path) -> list`: reads `.csv` or `.json`.

## Output
The input fields plus `unit` (string) and `alarm` (boolean). `alarm = value > threshold`; equality is not an alarm.

## Errors (`CODE:field`)

| Code | Meaning |
|---|---|
| E_EMPTY | no records |
| E_MISSING | field absent or blank |
| E_TYPE | not a finite number |
| E_FORMAT | bad ID or timestamp |
| E_ENUM | unknown sensor or status |
| E_RANGE | outside the assumed range |
| E_DUPLICATE | repeated sample_id |

Checks stop at the first error in each row.
