# ds02 — Count fault codes and look up readings

**Time:** about 45 minutes (3 exercises) · **Read first:** the ds02 Read First page in your tracker · **You edit:** `starter/hash_maps.py`

## What you're building

A test bench logs fault codes, integer readings, and samples from named channels. Write helpers that tally codes, find two readings that add to a target, and organize samples by channel.

## How this works

1. Open `sets/ds02/starter/hash_maps.py`. Replace the `raise NotImplementedError(...)` line for the exercise you're working on. Keep its function signature and docstring. Leave `tests/` as supplied.
2. Press **Ctrl+Shift+B → Test: ds02** or run `bash tools/run.sh ds02` from the repository folder. In Windows PowerShell, run `powershell -NoProfile -ExecutionPolicy Bypass -File tools\run.ps1 ds02`. Expect `Exercises: 0 / 3 passed` at first. Rerun after each exercise.
3. Report **all pass / partial / stuck** in the tracker.

## New idea

A Python dictionary maps each key to a value. Like a set, it uses the key's **hash** to help find where the key is stored. A lookup or update takes **O(1) time on average**. Start with `{}`. Use `table.get(key, default)` when a missing key should give you a default.

Choose what the value should store. A fault code can map to a count, a reading can map to an earlier index, and a channel can map to a list of samples.

Let `n` be the number of readings. A nested loop looking for a pair may check `n × (n - 1) / 2` pairs. That's **O(n²)** time. With a dictionary, you can look up the reading you need at each step and scan once. That's **O(n) average time** and **O(n) extra space** when the readings are all distinct. The tests count work on shuffled fault codes in E1 and readings with a late match in E2.

Try saying this out loud. “For each reading, I use the target to work out the value I still need. I can look it up in constant time on average. I make one pass, and I may store one index per reading.”

## Exercises

### E1 — Count fault codes (easy, ~12 min)

**Goal:** Return a plain dictionary with the count for each code that appears. Match codes exactly, including case and whitespace. Return an empty dictionary for an empty list. Use a dictionary for **O(n) average time**.

**Signature:** `def count_codes(codes: list[str]) -> dict[str, int]:`

```python
count_codes(["E2", "E7", "E2"])  # {"E2": 2, "E7": 1}
count_codes(["E2", "e2"])        # {"E2": 1, "e2": 1}
count_codes([])                  # {}
```

**If you're stuck:**

1. What should the count be just before a code appears for the first time?
2. Scan once and use each code as a key in a dictionary of counts.
3. Use `dict.get` with a default of zero. Add one and write the new count back under the same key. Python also has `collections.Counter` for tallies. Convert its result to a plain dict if you try it.

### E2 — Find two readings that add to a target (easy, ~13 min)

**Goal:** Return a tuple of zero-based indexes `(i, j)` with `i < j` and `readings[i] + readings[j] == target`. If several pairs work, choose the smallest `j`, then the smallest `i` for that `j`. Return `None` if there's no pair. Scan once with a dictionary from value to index for **O(n) average time**.

**Signature:** `def pair_for_target(readings: list[int], target: int) -> tuple[int, int] | None:`

```python
pair_for_target([3, 1, 3, 7], 10)  # (0, 3)
pair_for_target([1, 4, 6, 9], 10)  # (1, 2)
pair_for_target([5], 10)           # None
```

**If you're stuck:**

1. If the current reading is 7 and the target is 10, what earlier reading would make a pair?
2. Use `enumerate` to scan possible right indexes. Look for the missing value in a dictionary of earlier readings.
3. Look up the missing value before storing the current reading so the two indexes stay distinct. Keep the first index for each value. Index zero is a valid hit.

### E3 — Group samples and find the busiest channel (medium, ~20 min)

**Goal:** Group values by exact channel name and keep each channel's values in arrival order, including repeats. Return `{}` for no samples. Also return the name of the channel with the most samples, or `None` for no samples. Break ties by whichever tied channel appeared first. A sample with the wrong number of fields raises `ValueError` in either function. Assume the supplied channel names and values otherwise have the stated types.

**Signatures:** `def group_by_channel(samples: list[tuple[str, float]]) -> dict[str, list[float]]:` and `def top_channel(samples: list[tuple[str, float]]) -> str | None:`

```python
group_by_channel([("A", 2.5), ("B", 4.0), ("A", 1.0)])  # {"A": [2.5, 1.0], "B": [4.0]}
top_channel([("A", 2.5), ("B", 4.0), ("B", 1.0), ("A", 2.0)])  # "A"
top_channel([])  # None
```

**If you're stuck:**

1. What should each channel name point to if you need to keep every sample in order?
2. Unpack each pair into its channel and value. On the channel's first appearance, start a fresh list for it. Append the value to that list.
3. Reuse the groups to compare their lengths. Python dictionaries iterate keys in insertion order. When two group lengths match, keep the channel you already chose.

## Explain it out loud

Take a minute before you run the final tests.

1. Clarify what to return if E2 has no pair or more than one pair.
2. Say what each dictionary stores. Give the average time and extra space for each function in terms of the number of input items.
3. Predict what happens for an empty list, one item, two equal readings, and two channels tied for most samples.
4. Give an example where replacing the earlier index would return the wrong pair. Give another where the earliest channel to reach the final count differs from the channel that appeared first.
