# ds03 — Order samples and combine fault windows

**Time:** about 45 minutes (3 exercises) · **Read first:** the ds03 Read First page in your tracker · **You edit:** `starter/windows.py`

## What you're building

A test bench collects readings from several channels and records when faults are active. Write helpers that put the readings in order, combine fault windows, and find the ticks when the bench is clear.

## How this works

1. Open `sets/ds03/starter/windows.py`. Replace the `raise NotImplementedError(...)` line for the exercise you're working on. Keep its function signature and docstring. Leave `tests/` as supplied.
2. Press **Ctrl+Shift+B → Test: ds03** or run `bash tools/run.sh ds03` from the repository folder. In Windows PowerShell, run `powershell -NoProfile -ExecutionPolicy Bypass -File tools\run.ps1 ds03`. Expect `Exercises: 0 / 3 passed` at first. Rerun after each exercise.
3. Report **all pass / partial / stuck** in the tracker.

## New idea

`sorted(items, key=...)` returns a new list. The key function tells Python what to compare for each item. A tuple key compares its first part first, then its second part when the first parts tie. Python's sort is **stable**. Items with equal keys keep their original relative order.

If you compare every fault window with every later window, then `n` separate windows take `n × (n - 1) / 2` comparisons. That's **O(n²)** time. Sort by start time and you can compare each window with just the current merged window. Once the next start is past the current end, all later starts are past it too.

Sorting takes **O(n log n)** time in the worst case and the scan takes **O(n)**. The sorted copy and result can each hold up to **n** windows, so space is **O(n)**. E2 checks endpoint comparisons and extra memory on separate windows.

Try saying this out loud. “I sort by start, then scan once. A later start can only overlap the window I’m still building. The sort dominates, so the total is O of n log n time.”

## Exercises

### E1 — Order channel samples (easy, ~12 min)

**Goal:** Return a new list of `(channel, time, reading)` tuples, ordered by channel name and then by time, both ascending. Keep the original order of samples with equal channel and time. Leave the input list unchanged.

**Signature:** `def order_samples(samples: list[tuple[str, int, float]]) -> list[tuple[str, int, float]]:`

```python
order_samples([("B", 0, 1.2), ("A", 2, 6.5), ("A", 1, 7.0)])
# [("A", 1, 7.0), ("A", 2, 6.5), ("B", 0, 1.2)]
order_samples([("A", 1, 9.0), ("A", 1, 2.0)])  # Same order
order_samples([])                             # []
```

**If you're stuck:**

1. Which two fields decide where a sample goes?
2. Use `sorted` with a key function that returns a tuple containing those two fields.
3. Python's sort is stable. Trace two samples that should stay in input order and ask what their keys must have in common.

### E2 — Merge fault windows (easy, ~13 min)

**Goal:** Each `(start, end)` covers both endpoints. Merge overlaps and shared endpoints, return the merged windows in start order, and leave the input unchanged. One window ending at 2 and another starting at 3 stay separate. Raise `ValueError` if any start exceeds its end. Aim for **O(n log n)** time.

**Signature:** `def merge_windows(windows: list[tuple[int, int]]) -> list[tuple[int, int]]:`

```python
merge_windows([(7, 8), (1, 3), (3, 6)])  # [(1, 6), (7, 8)]
merge_windows([(4, 9), (5, 6)])          # [(4, 9)]
merge_windows([(5, 4)])                  # Raises ValueError
```

**If you're stuck:**

1. If the windows arrive in start order, which output window could the next one overlap?
2. Keep a result list. Compare the incoming start with the last result's end.
3. If there is no last window or the incoming start is past its end, append the incoming window. Otherwise keep the last window's start and use the larger of the two ends. Check each input window for reversed endpoints.

### E3 — Find uncovered ticks (medium, ~20 min)

**Goal:** Return the maximal inclusive ranges of uncovered integer ticks inside `[start, end]`, in start order. Only coverage inside the requested bounds matters. Leave the input unchanged. Raise `ValueError` for reversed bounds or any reversed window, even one outside the bounds.

**Signature:** `def uncovered_gaps(windows: list[tuple[int, int]], start: int, end: int) -> list[tuple[int, int]]:`

```python
uncovered_gaps([(8, 12), (-2, 2), (5, 5)], 0, 10)  # [(3, 4), (6, 7)]
uncovered_gaps([(1, 2), (3, 4)], 1, 4)             # []
uncovered_gaps([], 6, 6)                           # [(6, 6)]
uncovered_gaps([], 6, 5)                           # Raises ValueError
```

**If you're stuck:**

1. After a covered window ends, which tick is the next one you need to account for?
2. Reuse E2. Track the next tick you still need to account for. Skip merged windows entirely outside the bounds and clip the rest to the bounds.
3. If the next tick is before a clipped window's start, save a gap ending one tick before that start. After the window, move to one tick past its end. Check for a final gap through `end`.

## Explain it out loud

Take a minute before you run the final tests.

1. Clarify how E1 breaks ties, what counts as touching in E2, and whether E3 includes both endpoint ticks.
2. Say what sorting gives you before the scan. Give the time and space for each function in terms of the number of input items.
3. Predict what happens for an empty input, a window inside another window, and a request for one tick.
4. Give a test that distinguishes sharing an endpoint from starting one tick later. Say what E2 and E3 would each return.
