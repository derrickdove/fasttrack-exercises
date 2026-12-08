# ds07 — Scan consecutive bench readings and fault codes

**Time:** about 45 minutes (3 exercises) · **Read first:** the ds07 Read First page in your tracker · **You edit:** `starter/windows.py`

## What you're building

A test bench records readings and fault codes in the order they arrive. Write helpers that find the highest average over a fixed stretch, measure the longest stretch of stable readings, and find the longest stretch of fault codes without repeats.

## How this works

1. Open `sets/ds07/starter/windows.py`. Replace the `raise NotImplementedError(...)` line for the exercise you're working on. Keep its function signature and docstring. Leave `tests/` as supplied.
2. Press **Ctrl+Shift+B → Test: ds07** or run `bash tools/run.sh ds07` from the repository folder. In Windows PowerShell, run `powershell -NoProfile -ExecutionPolicy Bypass -File tools\run.ps1 ds07`. Expect `Exercises: 0 / 3 passed` at first. Rerun after each exercise.
3. Report **all pass / partial / stuck** in the tracker.

## New idea

A **window** is a consecutive part of a list. Track it with its left and right indexes, both included. Its length is `right - left + 1`.

In a fixed-size window, the same number of items stays inside as the window moves. To keep a running sum, subtract the item leaving on the left and add the item arriving on the right. Adding all `k` readings again at each position takes **O((n - k + 1) × k)** time. Keeping the sum takes **O(n)** time and **O(1)** extra space. E1 checks reads and extra memory on wide windows.

A variable-size window grows to include a new item and shrinks when a rule breaks. A dictionary can track counts of items currently inside. Decrement the count when an item leaves and delete its entry at zero. For E3, a dictionary of most recent positions lets you move the left edge directly past a repeat.

Try saying this out loud. “I move the right edge one item at a time. If the window breaks the rule, I move the left edge forward until the window is valid again. Then I compare its length with the best one so far.”

## Exercises

### E1 — Find the highest window average (easy, ~12 min)

**Goal:** Return the highest average of any `k` consecutive finite readings. Raise `ValueError` if `k < 1` or `k > len(readings)`. Use a running sum for **O(n)** time. Preserve small readings when a much larger reading leaves the window and handle sums that exceed the float range even though the average is finite.

**Signature:** `def max_window_average(readings: list[float], k: int) -> float:`

```python
max_window_average([2.0, 7.0, 5.0, 1.0], 2)  # 6.0
max_window_average([-5.5, -4.5, -2.5], 2)    # -3.5
max_window_average([], 1)                   # Raises ValueError
```

**If you're stuck:**

1. When two neighboring windows overlap, which two readings change?
2. Sum the first `k` readings and use that sum as your starting best.
3. A float total for `[-1e16, 1.0]` can lose the `1.0` before the window moves. Finite floats are exact fractions with power-of-two denominators. Use `as_integer_ratio()` to find those fractions. How could you express them in the same units so the running total can use integers?

### E2 — Find the longest stable run (easy, ~13 min)

**Goal:** Return the length of the longest consecutive run whose maximum minus minimum is at most `tolerance`. A spread of exactly `tolerance` counts. Return `0` for no readings and raise `ValueError` for negative tolerance, even when the list is empty. The tests use small lists so recomputing the minimum and maximum is fine.

**Signature:** `def longest_stable_run(readings: list[int], tolerance: int) -> int:`

```python
longest_stable_run([10, 12, 11, 18, 17], 2)  # 3
longest_stable_run([5, 5, 4, 5], 0)          # 2
longest_stable_run([], 2)                    # 0
longest_stable_run([7], -1)                  # Raises ValueError
```

**If you're stuck:**

1. Once the newest reading is inside, what two values tell you whether the run is stable?
2. Add readings by moving the right edge. If the spread is too large, move the left edge forward.
3. Recheck the spread after every move of the left edge. Once it fits, compare the current length against the best length so far.

### E3 — Find the longest run of distinct codes (medium, ~20 min)

**Goal:** Return the length of the longest consecutive window where each fault code appears once. Match codes exactly and return `0` for an empty list. Use a dictionary of most recent positions for **O(n) average time**.

**Signature:** `def longest_distinct_codes(codes: list[str]) -> int:`

```python
longest_distinct_codes(["E2", "E7", "E2", "E9", "E1"])  # 4
longest_distinct_codes(["E2", "E7", "E7", "E2"])        # 2
longest_distinct_codes([])                             # 0
```

**If you're stuck:**

1. If a code repeats inside the current window, how far do you need to move the left edge?
2. Use `enumerate` and a dictionary that remembers the most recent index of each code.
3. If the previous index is at or to the right of the current left edge, jump to one position after it. Then record the new index and compare the valid window length with the best.

## Explain it out loud

Take a minute before you run the final tests.

1. Clarify which window size and tolerance values are valid, and whether fault codes are case-sensitive.
2. Say what you update when a reading enters or leaves the window. Give the time and extra space for each function. With direct rescans in E2, use `w` for the longest valid window. Each edge moves at most `n` times, and each scan covers at most `w + 1` items, so for nonempty input the time is **O(n × w)** and a slice uses **O(w)** extra space.
3. Predict what happens for empty input, a single reading, and a run of equal readings.
4. Give one test where the best window ends at the last reading and one where a code repeats outside the current window.
