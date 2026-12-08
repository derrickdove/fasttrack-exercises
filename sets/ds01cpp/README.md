# ds01cpp - Find repeated readings and fault codes

**Time:** about 30 minutes | **You edit:** `starter/duplicates.cpp`

You solved this in Python on Day 8. Now solve it in C++20 using the same test bench readings and fault codes.

From the repo root, run `bash tools/run.sh ds01cpp` or, in Windows PowerShell, `powershell -NoProfile -ExecutionPolicy Bypass -File tools\run.ps1 ds01cpp`. The runner compiles C++20 and runs the bundled doctest checks. Expect `Exercises: 0 / 3 passed` at first. Replace each starter body, uncomment the parameter names you use, and rerun after each exercise. Leave `tests/` as supplied.

| Python | C++ | How to use it here |
| --- | --- | --- |
| `set` | `std::unordered_set<T>` | Remember values you've seen. `contains(value)` checks membership and `insert(value)` adds a value. |
| `dict` | `std::unordered_map<Key, Value>` | Map a reading to its last index. Use `find(key)` to look up a key without inserting it. |
| `None` | `std::optional<T>` | Return `std::nullopt` for an empty optional. Return the value itself to fill it. |

Hash-table lookups and insertions take O(1) time on average. A single scan does O(n) hash-table operations, while comparing every pair of distinct readings does O(n²) comparisons.

## E1 - Flag a repeated reading (~8 min)

`bool has_duplicate(const std::vector<Reading>& readings)`

Return true if any reading occurs twice or more. Empty and single-element vectors return false. Use a hash set for O(n) average time. The supplied `Reading` type wraps an integer and counts hashing and comparisons so tests can check work without a timer. Integer literals in the examples convert to readings automatically. For example, `has_duplicate({12, -2, 12})` returns true.

**If you're stuck**

1. What do you need to remember about the readings that came before this one?
2. Scan once and store earlier readings in a `std::unordered_set<Reading>`.
3. Check membership before inserting. A hit lets you return immediately.

## E2 - Report the first fault code to recur (~9 min)

`std::optional<std::string> first_repeat(const std::vector<std::string>& codes)`

Scan left to right and return the first code you encounter for the second time, matching strings exactly. Return `std::nullopt` if none repeats. For example, `first_repeat({"E2", "E7", "E9", "E7", "E2"})` returns an optional containing `"E7"`.

**If you're stuck**

1. At which position in the example can you first report a repeat?
2. Let the vector supply the order and use an unordered set to remember earlier codes.
3. Return the current code at the first hit. Return an empty optional after the loop.

## E3 - Catch readings that recur nearby (~13 min)

`bool repeats_within(const std::vector<int>& readings, int k)`

Return true if equal readings occur at distinct zero-based indexes `i < j` with `j - i <= k`. A gap of exactly `k` counts. Zero always returns false. Negative `k` throws `std::invalid_argument`, even with no readings. For example, `repeats_within({8, 4, 8}, 2)` returns true, and lowering `k` to 1 makes it false.

**If you're stuck**

1. Which earlier occurrence gives the smallest gap?
2. Loop over the vector by index. Map each reading to its latest index and look up that index before updating it.
3. Reject negative `k` first. Compare the gap to a nonnegative limit of the same type as the indexes.

## Explain it out loud

- Why does E2 return `"E7"` in the example? What does an empty optional represent?
- What does each container remember? How much time and extra space do you expect as the input grows?
- Why does E3 need the latest index? What happens at a gap of exactly `k`, at zero, and with an empty input and negative `k`?
