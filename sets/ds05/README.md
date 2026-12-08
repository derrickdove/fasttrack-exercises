# ds05 — Search sorted readings and sample rates

**Time:** about 45 minutes (3 exercises) · **Read first:** the ds05 Read First page in your tracker · **You edit:** `starter/search.py`

## What you're building

A test bench keeps readings in sorted order. Write helpers that find a reading, locate the first reading that reaches a limit, and choose the slowest sample rate that can finish a run on time.

## How this works

1. Open `sets/ds05/starter/search.py`. Replace the `raise NotImplementedError(...)` line for the exercise you're working on. Keep its function signature and docstring. Leave `tests/` as supplied.
2. Press **Ctrl+Shift+B → Test: ds05** or run `bash tools/run.sh ds05` from the repository folder. In Windows PowerShell, run `powershell -NoProfile -ExecutionPolicy Bypass -File tools\run.ps1 ds05`. Expect `Exercises: 0 / 3 passed` at first. Rerun after each exercise.
3. Report **all pass / partial / stuck** in the tracker.

## New idea

A scan can check all `n` readings, which takes **O(n) time**. In a sorted list you can check the middle reading and rule out half the remaining indexes at each step. That gives **O(log n) time** and **O(1) extra space** for a loop. E1 and E2 count comparisons on large inputs. E2 also checks that the search avoids a full input copy.

Say what `lo` and `hi` mean before writing the loop. With a half-open range `[lo, hi)`, any remaining match is at or after `lo` and strictly before `hi`. At the start, `hi` can be the list length. When `lo == hi`, the range is empty. Check that each update shrinks the range, even when only one candidate remains.

An insertion point is a gap where a new reading would preserve sorted order. Equal values can make more than one gap valid. For a minimum feasible rate, the candidates are integers and each rate passes or fails a deadline check. If one rate passes, every faster rate passes too. Binary search can find the first passing rate without trying each rate in order.

## Exercises

### E1 — Find a reading (easy, ~12 min)

**Goal:** Return a zero-based index for `value` in a nondecreasing list. If several entries match, any matching index is fine. Return `-1` if the value is absent. Write your own binary search loop in **O(log n) time** without `bisect` or `.index()`.

**Signature:** `def find_reading(sorted_readings: list[int], value: int) -> int:`

```python
find_reading([-3, 0, 4, 9], 4)  # 2
find_reading([-3, 0, 4, 9], 5)  # -1
find_reading([], 4)             # -1
```

**If you're stuck:**

1. If the middle reading is smaller than the target, which readings can you rule out?
2. Start with all indexes in a half-open range. Compare the middle reading with the target and return immediately on a match.
3. When the middle reading is too small, start the next range one position after it. When it is too large, end the range just before it by setting the exclusive end to the middle index.

### E2 — Find the first reading at or above a limit (easy, ~13 min)

**Goal:** Return the first index whose reading is greater than or equal to `limit`. Return the list length if no reading qualifies. Readings are already in nondecreasing order. Neither the readings nor the limit contain NaN. Use **O(log n) time**. You can use `bisect`.

**Signature:** `def first_at_or_above(sorted_readings: list[float], limit: float) -> int:`

```python
first_at_or_above([0.5, 2.5, 2.5, 8.0], 2.5)  # 1
first_at_or_above([0.5, 2.5, 2.5, 8.0], 3.0)  # 3
first_at_or_above([0.5, 2.5, 2.5, 8.0], 9.0)  # 4
```

**If you're stuck:**

1. Where could you insert the limit and keep the list sorted? Which position should you choose if the limit appears twice?
2. If the middle reading equals the limit, could any earlier reading still qualify?
3. At the boundary, every reading before it is strictly below the limit. How could each comparison help you narrow the range containing that boundary?

### E3 — Find the minimum sample rate (medium, ~20 min)

**Goal:** Each burst has a positive integer size. At rate `r` samples per second, a burst of size `b` takes `ceil(b / r)` whole seconds. Treat each burst separately and add those times. Return the smallest integer rate `r >= 1` that finishes within `seconds`. Raise `ValueError` if `seconds < len(burst_sizes)`. An empty list with nonnegative time returns `1`. Use binary search on the rate.

**Signature:** `def min_sample_rate(burst_sizes: list[int], seconds: int) -> int:`

```python
min_sample_rate([7, 10], 4)  # 5 (2 + 2 seconds)
min_sample_rate([7, 10], 2)  # 10 (1 + 1 seconds)
min_sample_rate([], 0)       # 1
min_sample_rate([7, 10], 1)  # Raises ValueError
```

**If you're stuck:**

1. If a rate misses the deadline, can a slower rate meet it? What if a rate finishes in time?
2. After checking that there is enough time for one second per burst, use the biggest burst as a rate that works for a nonempty list. Try a middle rate and add the time for each burst.
3. For positive integers, adding `r - 1` before floor-dividing by `r` rounds up without floats. Keep a passing middle rate as the new highest candidate. After a failing rate, start just above it.

## Explain it out loud

Take a minute before you run the final tests.

1. Clarify whether readings are sorted, which duplicate index is acceptable, and what to return when no reading qualifies.
2. Say what your bounds mean and why each update shrinks the range. Give the time and extra space. For E3, count the work to check one rate and the number of rates checked.
3. Predict what happens with no readings, one reading, repeated readings equal to the limit, and too little time to process the bursts.
4. Give a reading at the last index to check your E1 bounds. Give a rate that meets the deadline exactly, then explain what happens if you lower that rate by one.
