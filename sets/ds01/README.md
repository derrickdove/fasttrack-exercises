# ds01 — Find repeated readings and fault codes

**Time:** about 45 minutes (3 exercises) · **Read first:** the ds01 Read First page in your tracker · **You edit:** `starter/duplicates.py`

## What you're building

A test bench records integer readings and string fault codes in the order they arrive. Write helpers that flag a repeated reading, report the first fault code to recur, and detect readings that recur close together.

## How this works

1. Open `sets/ds01/starter/duplicates.py`. Replace the `raise NotImplementedError(...)` line for the exercise you're working on. Keep its function signature and docstring. Leave `tests/` as supplied.
2. Press **Ctrl+Shift+B → Test: ds01** or run `bash tools/run.sh ds01` from the repository folder. In Windows PowerShell, run `powershell -NoProfile -ExecutionPolicy Bypass -File tools\run.ps1 ds01`. Expect `Exercises: 0 / 3 passed` at first. Rerun after each exercise.
3. Report **all pass / partial / stuck** in the tracker.

## New idea

A Python set stores unique values. To check membership, write `value in seen`. Python uses the value's **hash**, a number that helps it find where the value would be stored. Checking membership and adding an item with `seen.add(value)` each take **O(1) time on average**. Use `set()` to start with an empty set.

Let `n` be the number of readings. If a nested loop compares each reading with every later reading, a list of distinct readings takes `n × (n - 1) / 2` comparisons. Double the input and the comparison count grows to about four times as many. That's **O(n²)** time.

With a set, one pass makes at most one membership check and one addition per reading. That's **O(n) average time** and **O(n) extra space** when the readings are all distinct. E1 includes a timed check with 300,000 distinct readings.

Try saying this out loud. “If there are n readings, I scan the list once and do a constant amount of work per reading on average. That's O of n average time. I may store all n readings, so the extra space is O of n.”

## Exercises

### E1 — Flag a repeated reading (easy, ~12 min)

**Goal:** Return `True` if any integer appears at least twice. Return `False` if all values are distinct, including when the input is empty or has one value. Use a set for **O(n) average time**.

**Signature:** `def has_duplicate(readings: list[int]) -> bool:`

```python
has_duplicate([12, -2, 12])  # True
has_duplicate([12, -2, 7])   # False
has_duplicate([])           # False
```

**If you're stuck:**

1. As each reading arrives, what do you need to remember about the readings you've already seen?
2. Walk through the list once and keep a set of the values from earlier positions.
3. Check the current value against the set before adding it. A hit ends the search. If you reach the end without a hit, every reading was distinct.

### E2 — Report the first fault code to recur (easy, ~13 min)

**Goal:** Scan the fault codes left to right and return the first code you encounter for a second time. Match codes exactly. Return `None` if the scan reaches the end without a repeat.

**Signature:** `def first_repeat(codes: list[str]) -> str | None:`

```python
first_repeat(["E2", "E7", "E9", "E7", "E2"])  # "E7"
first_repeat(["E9", "E9", "E9"])              # "E9"
first_repeat(["E2", "E7"])                    # None
```

**If you're stuck:**

1. In the first example, at what position can you first say that some code has appeared twice?
2. Reuse the idea of remembering earlier values while scanning. The list supplies the order.
3. When membership tells you you've seen the current code, return that code immediately. Decide what to return after the loop if no lookup found a repeat.

### E3 — Catch readings that recur nearby (medium, ~20 min)

**Goal:** Return `True` if equal readings occur at two positions `i < j` with `j - i <= k`. Otherwise return `False`. Positions are zero-based indexes. A gap of exactly `k` counts. Raise `ValueError` if `k < 0`, even for an empty list. When `k == 0`, return `False`.

**Signature:** `def repeats_within(readings: list[int], k: int) -> bool:`

```python
repeats_within([8, 4, 8], 2)   # True: indexes 0 and 2
repeats_within([8, 4, 8], 1)   # False: the gap is 2
repeats_within([8, 8], 0)      # False
repeats_within([], -1)        # Raises ValueError
```

**If you're stuck:**

1. When the current reading has appeared several times, which earlier position is closest?
2. Use `enumerate` to get each index and reading. Keep a dictionary from reading to its most recent earlier index.
3. Check for a negative limit before scanning. For each reading you've seen, compare the gap to `k`. If the gap is too large, record the current index so the next occurrence can use it.

## Explain it out loud

Take a minute before you run the final tests.

1. Clarify what counts as a repeat in E2 and whether E3 includes a gap of exactly `k`.
2. Say what your set or dictionary remembers. Give the average time and extra space for each function in terms of the number of input items.
3. Predict what happens for an empty list, a single reading, all equal readings, and a negative or zero `k`.
4. Give a test that distinguishes the first code to appear from the first to recur. Give another that puts equal readings exactly `k` positions apart, then say what happens if you lower `k` by one.
