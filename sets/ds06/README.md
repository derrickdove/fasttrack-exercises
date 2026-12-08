# ds06 — Scan bench readings with two pointers

**Time:** about 45 minutes (3 exercises) · **Read first:** the ds06 Read First page in your tracker · **You edit:** `starter/two_pointers.py`

## What you're building

A test bench keeps sorted reference readings, samples with missing values, and timestamp logs from two instruments. Find a pair of readings that adds up to a target, pack the valid samples at the front of their list, and combine the logs.

## How this works

1. Open `sets/ds06/starter/two_pointers.py`. Replace the `raise NotImplementedError(...)` line for the exercise you're working on. Keep its function signature and docstring. Leave `tests/` as supplied.
2. Press **Ctrl+Shift+B → Test: ds06** or run `bash tools/run.sh ds06` from the repository folder. In Windows PowerShell, run `powershell -NoProfile -ExecutionPolicy Bypass -File tools\run.ps1 ds06`. Expect `Exercises: 0 / 3 passed` at first. Rerun after each exercise.
3. Report **all pass / partial / stuck** in the tracker.

## New idea

A **pointer** here is a list index that moves. Two indexes can start at opposite ends of a sorted list, follow each other through one list, or scan two lists side by side.

Trying every pair of readings takes **O(n²)** time in the worst case. In a sorted list, comparing the two ends lets you rule out one end at a time. Each move shrinks the search, so the scan takes **O(n) time** and **O(1) extra space**.

For compaction, a **read** index visits each position and a **write** index marks the next slot for a reading you keep. The write index never gets ahead of the read index, so you can reuse the input list without overwriting anything you still need to read.

Try saying this out loud. “Each pointer only moves in one direction. I can count the total moves to explain the runtime.”

## Exercises

The list arguments are required. Passing `None` for a whole list raises `TypeError`. For E1 and E3, assume the given lists are sorted in nondecreasing order.

### E1 — Find a pair that hits the target (easy, ~12 min)

**Goal:** Return any pair of zero-based indexes `(i, j)` with `i < j` whose readings add up to `target`. Return `None` if no pair works. Leave the input unchanged. Use two pointers for **O(n) time** and **O(1) extra space**.

**Signature:** `def pair_in_sorted(sorted_readings: list[int], target: int) -> tuple[int, int] | None:`

```python
pair_in_sorted([1, 3, 6, 8], 9)  # (0, 3) or (1, 2)
pair_in_sorted([4, 4], 8)        # (0, 1)
pair_in_sorted([4], 8)           # None
```

**If you're stuck:**

1. What sum do you get from the smallest and largest readings still in play?
2. Put one index at each end. Ask which end you can rule out when their sum is too small or too large.
3. When the sum is too small, even the largest remaining partner won't help the left reading. Move left forward. When the sum is too large, move right back. Keep looking while the indexes are distinct.

### E2 — Pack valid readings at the front (easy, ~13 min)

**Goal:** Keep every value except `None`, including zero. Write the kept values at the front of the same list in their original order and return their count. Keep the list length unchanged. The contents after the kept prefix can be anything. Use **O(n) time** and **O(1) extra space**.

**Signature:** `def compact_valid(readings: list[float | None]) -> int:`

```python
readings = [None, 0.0, None, 2.5]
count = compact_valid(readings)  # 2
readings[:count]                 # [0.0, 2.5]
compact_valid([None, None])      # 0
```

**If you're stuck:**

1. Where should the next valid reading go after you've kept two readings?
2. Before each read, the prefix up to the write index contains exactly the valid readings you have seen, in order.
3. The write index stays at or behind the read index. How can you extend the prefix without overwriting an unread value?

### E3 — Merge timestamp logs (medium, ~20 min)

**Goal:** Return a new sorted list containing every timestamp from both logs, including duplicates. Leave both inputs unchanged. Use **O(n + m) time** for lists of lengths `n` and `m`. Skip `sorted()` and `.sort()`.

**Signature:** `def merge_sorted_logs(a: list[int], b: list[int]) -> list[int]:`

```python
merge_sorted_logs([2, 7], [1, 7, 9])  # [1, 2, 7, 7, 9]
merge_sorted_logs([], [4])           # [4]
merge_sorted_logs([], [])            # []
```

**If you're stuck:**

1. Which two timestamps could be the smallest one you haven't used yet?
2. Keep one index per log and append the smaller of the two current timestamps. Advance only the index you took it from.
3. For a tie, take either timestamp and leave the other for a later step. Once one log runs out, add what remains of the other log in order.

## Explain it out loud

Take a minute before you run the final tests.

1. Clarify what to return if there is more than one matching pair and what the caller can use after compaction.
2. Say what each pointer tracks. Explain why each move is safe and give the time and extra space for each function.
3. Predict what happens with empty lists, one reading, repeated timestamps, and a valid reading of zero.
4. Give a pair test that would fail if you reused an index. Give a merge test in which either input can run out first.
