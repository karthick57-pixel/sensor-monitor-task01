Task 01: Define interfaces (simulated sensor monitor)
Files
INTERFACE_SPEC.md: main deliverable
input/: supplied synthetic files, unchanged
src/sensor.py: reference implementation; src/run_tests.py: validation
output/readings.csv: processed output
evidence/: validation.csv, test_log.txt, run_log.txt
Workflow and reproduction
Python 3.8 or later, no packages. Run from this folder:

python3 src/sensor.py input/practice-data.csv output/readings.csv
python3 src/run_tests.py
practice-data.csv -> validation -> unit and alarm added -> readings.csv

Decisions and assumptions
The data dictionary gives no physical units, so V, A and degC were chosen. Ranges are also assumptions.
One record holds one reading from one sensor. The unit follows from sensor, so the input format is unchanged.
alarm is strictly value > threshold.
status is kept as supplied. Its meaning is undefined and it does not affect alarm.
mock-input.json is treated as a second form of the practice data (checked by T10).
Limitations
Software simulation only: no hardware, bus protocol, sampling rate, noise or calibration.
Negative voltage and current are rejected, so AC or bidirectional signals are not covered.
Timestamp order and intervals are not checked.
T01 to T09 use synthetic variations of the first practice row, defined in run_tests.py.
Tools
Python standard library. Prepared with help from Claude (AI).
