# c09 - STL containers for interview problems

**Time:** about 40 minutes | **Read first:** c09 Read First in the tracker | **You edit:** `starter/bench_readings.cpp`.

## What you're building

Count fault codes, spot a repeated sample ID, and collect the latest readings from each channel of a test bench.

A `std::vector` is an ordered sequence like a Python list. Use `std::unordered_map` for key-to-value lookups like a Python `dict`, and `std::unordered_set` for membership like a Python `set`. C++ unordered containers have no guaranteed iteration order. Use a range-for to scan the input, and pass a lambda to `std::sort` when readings have more than one sort key.

## How this works

1. On Windows, the runner uses Visual Studio C++ (MSVC) when the C++ tools are installed. Otherwise, have `g++` or `clang++` on PATH.
2. Edit the file listed above and leave `tests/` alone. From the repo root, run `bash tools/run.sh c09` or, in Windows PowerShell, `powershell -NoProfile -ExecutionPolicy Bypass -File tools\run.ps1 c09`. **Ctrl+Shift+B** also offers **Test: c09**. The runner compiles C++20 and runs the bundled doctest checks.
3. Expect `Exercises: 0 / 3 passed` before editing. If you see an input name written as `/*name*/`, remove the comment markers before using it. Rerun after each exercise and report **all pass / partial / stuck** in the tracker.

## Exercises

E1 and E2 take a supplied read-only `ReadingBatch<T>`. Use a range-for, `size()`, or indexing as you would with a vector. The batch counts element reads and tracks how far you scanned.

### E1 - Count fault codes (easy, 10 minutes)

**Goal:** Build a frequency table in one pass, reading each input code once.

**Signature:** `std::unordered_map<std::string, int> countFaultCodes(const ReadingBatch<std::string>& codes)`

**Contract:** Return one entry per distinct code with its occurrence count. Codes are case-sensitive, the empty string is a valid code, each count fits in an `int`, and empty input returns an empty map.

**Example:** `countFaultCodes({"TEMP", "LINK", "TEMP"})` returns a map containing `"TEMP": 2` and `"LINK": 1`.

**If you're stuck:** `counts[code]` creates a missing integer count at zero. How can you use `const auto&` to visit each string without copying it?

### E2 - Detect a repeated sample ID (easy, 10 minutes)

**Goal:** Keep a set of IDs you have seen and stop as soon as an ID repeats.

**Signature:** `bool has_duplicate(const ReadingBatch<int>& sampleIds)`

**Contract:** Scan from left to right and return true at the first repeat without reading any later IDs. If no ID repeats, scan to the end and return false. Empty and single-ID inputs return false. You may read an ID at the same position more than once.

**Examples:** `has_duplicate({12, 4, 12})` returns `true`. `has_duplicate({12, 4, 8})` returns `false`.

**If you're stuck:** `seen.insert(id).second` is false if the ID already exists. Try reserving for up to `sampleIds.size()` unique IDs before the loop.

### E3 - Keep the latest readings per channel (medium, 20 minutes)

**Goal:** Sort a vector with a lambda, then take up to `k` readings from each channel.

**Signature:** `std::vector<BenchReading> latestReadingsPerChannel(std::vector<BenchReading> readings, int k)`

**Contract:** Each `BenchReading` has an integer `channel` and `time`. Return the latest `k` readings per channel, ordered by ascending channel and descending time within each channel. Identical pairs count as separate readings. Return all available readings for a channel with fewer than `k`, and return an empty vector for empty input or `k <= 0`. Passing the vector by value lets you sort the local copy.

**Example:** `latestReadingsPerChannel({{2, 5}, {1, 3}, {2, 8}, {1, 9}, {1, 4}}, 2)` returns `{{1, 9}, {1, 4}, {2, 8}, {2, 5}}`.

**If you're stuck:** Include `<algorithm>` and pass `std::sort` the vector's `begin()`, `end()`, and a lambda. Return true when the left reading belongs before the right. Compare channels first and break ties by comparing times. In a range-for over the sorted input, reset the number kept when you reach a new channel. You can call `reserve` on the result before appending if you want to allocate for the maximum possible output.

## Say it aloud

- Vector indexing is O(1). Why is `push_back` amortized O(1), and what does `reserve` change about size and capacity?
- Map and set lookup or insertion average O(1) per operation and can take O(n) in the worst case. Why do E1 and E2 take O(n) average time under constant-cost hashing and equality? What extra work comes with string keys in E1?
- A range-for over all `n` elements is O(n) with a constant-time body. `std::sort` uses O(n log n) comparisons. Which step dominates E3? How much space does it use including the input copy and result?
