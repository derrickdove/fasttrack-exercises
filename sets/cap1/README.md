# Capstone 1 — Bench data checker

**Days 39–40 · two 60-minute sessions · Python**

A bench exports one row per reading. Build a small checker that loads the
measurements and per-channel limits, checks every row, and writes a report a
technician can use to find bad input and out-of-range measurements. Use the
standard library and pytest. Open the Capstone 1 Read First page in the tracker.

## Files

- `starter/bench_checker.py` contains your functions and a supplied command-line entry point.
- `data/measurements.csv` and `data/limits.json` are the sample inputs.
- `tests/test_e1_inputs.py`, `test_e2_limits.py`, and `test_e3_report.py` are supplied acceptance tests.
- `tests/test_mine.py` is where you add at least five tests of your own.

## Contract

All files are UTF-8. Use `pathlib.Path` arguments. The limits JSON is a valid
mapping such as `{"voltage": {"min": 4.8, "max": 5.2}}`, with finite numeric
bounds and `min <= max`. Assume that configuration schema. File and JSON
errors may propagate. Choose a report path separate from the input files.

### E1 · Load and validate

- `load_limits(path: Path) -> dict` reads and returns the JSON mapping.
- `read_measurements(path: Path, limits: dict) -> tuple[list[dict], list[dict]]`
  returns `(readings, rejected)` in CSV order within each list. Require the exact
  header `channel,value` or raise `ValueError`. Use CSV record numbers with
  the header as row 1. A quoted field can span physical lines.
- Strip surrounding whitespace from both fields. Reject each bad record with
  `{"row": n, "reason": reason}` and continue. Apply these checks in order:
  1. More than two fields → `"extra field"`.
  2. Fewer than two fields or either field blank → `"missing field"`.
  3. Value cannot become a finite float (including NaN or infinity) → `"non-numeric value"`.
  4. Channel absent from the limits mapping → `"unknown channel"`.
- Each valid reading looks like `{"row": 2, "channel": "voltage", "value": 5.0}`.

### E2 · Check a reading

- `within_limits(channel: str, value: float, limits: dict) -> bool` takes a valid
  reading's channel and value. Use that channel's bounds and include both endpoints.

### E3 · Produce the report and run the sample

- `build_report(readings: list[dict], rejected: list[dict], limits: dict) -> dict`
  returns `status` (`"PASS"` or `"FAIL"`), integer counts `passed`, `failed`,
  and `rejected`, and lists `failures` and `rejections`. Put the original
  out-of-range reading dicts in `failures` and the rejection dicts in
  `rejections`, preserving order within each list. PASS requires at least one
  reading, zero failures, and zero rejections.
- `write_report(path: Path, report: dict) -> None` replaces the output with four
  header lines, then one line per failure and one per rejection, in that order.
  Use `Row {row}: {channel}={value} out of range` and `Row {row}: {reason}`
  for details. End the file with a newline.
- `check_file(csv_path: Path, limits_path: Path, report_path: Path) -> dict`
  loads, checks, writes, and returns the report.

## Day 39 · Parse and check (60 minutes)

- **10 min** — Read the contract and predict the outcome of each sample row.
- **35 min** — Implement E1. Use `csv.reader`, `json.load`, and `math.isfinite`.
  Run the E1 file and confirm a valid row after bad input still gets through.
- **15 min** — Implement E2. Run the E2 file and check both boundaries.

## Day 40 · Report, test, and demo (60 minutes)

- **25 min** — Implement E3 and run the sample from the repository root.
- **25 min** — Write and run at least five distinct `test_e3_*` functions in
  `tests/test_mine.py`. In each collected test, assert a result from
  `starter.bench_checker` or use `pytest.raises` around a call to it. You can
  put the assertion in a module-level helper in the same file or assert on a
  starter result returned by such a helper or a pytest fixture. The assertion
  must run and check an expected result. Assertions such as `assert True` and
  `assert result == result` earn no credit. Each function counts once, and all
  of its collected cases must pass. Try a quoted channel containing a comma, equal limits, or a report
  with several out-of-range readings.
- **10 min** — Run the full set and demo it out loud.

Run progressively with `python -m pytest sets/cap1/tests/test_e1_inputs.py -q`
and the corresponding E2 file. To check E3 before writing your own tests, run
`python -m pytest sets/cap1/tests/test_e3_report.py -q -k "not write_five_tests"`.
Run everything from the repository root with
`python -m pytest sets/cap1 -q` or `./tools/run.ps1 cap1` in PowerShell.

Run the sample and open its report.

```powershell
python -m sets.cap1.starter.bench_checker sets/cap1/data/measurements.csv sets/cap1/data/limits.json sets/cap1/report.txt
Get-Content sets/cap1/report.txt
```

```text
Status: FAIL
Passed: 2
Failed: 1
Rejected: 3
Row 4: voltage=5.4 out of range
Row 5: missing field
Row 6: non-numeric value
Row 7: unknown channel
```

## Acceptance criteria

- E1 and E2 pass by the end of Day 39.
- E3 and at least five learner-written tests pass by the end of Day 40.
- The sample command creates the report above. All six data records appear in
  the counts. Both failed readings and rejected rows have row numbers.
- Demo the result out loud and record your outcome in the tracker.

## Demo it out loud

1. “I’ll run the checker on a CSV and a JSON config. The config gives each channel its own inclusive bounds.”
2. Point to the reading on the upper boundary, then row 4 and row 6. Explain why each passes, fails, or gets rejected.
3. Show the counts and diagnostics. Explain what would happen with a header-only CSV.
4. Run one test you wrote. Explain what behavior it checks and what change would make it fail.
