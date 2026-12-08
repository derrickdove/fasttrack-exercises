# ds08 — Queue commands and schedule the bench

**Time:** about 45 minutes (3 exercises) · **Read first:** the ds08 Read First page in your tracker · **You edit:** `starter/queues.py`

## What you're building

A test bench runs commands for its instruments, keeps its most recent readings, and gives each waiting job a turn. Write one helper for each task.

## How this works

1. Open `sets/ds08/starter/queues.py`. Replace the `raise NotImplementedError(...)` lines for the exercise you're working on. Keep the signatures and docstrings. Leave `tests/` as supplied.
2. Press **Ctrl+Shift+B → Test: ds08** or run `bash tools/run.sh ds08` from the repository folder. In Windows PowerShell, run `powershell -NoProfile -ExecutionPolicy Bypass -File tools\run.ps1 ds08`. Expect `Exercises: 0 / 3 passed` at first. Rerun after each exercise.
3. Report **all pass / partial / stuck** in the tracker.

## New idea

A queue is **first in, first out (FIFO)**. Add a new item at the back and take the oldest waiting item from the front. Import `deque` from `collections`, then use `append(x)` at the back and `popleft()` at the front. Each operation takes **O(1) time**. Check that the queue has an item before calling `popleft()`.

With a list, `pop(0)` shifts every remaining item one place left. Draining a list of `n` items shifts `(n - 1) + (n - 2) + ... + 1` items in total. That's **O(n²)** time. Draining a deque takes **O(n)** time. E1 checks execution order and counts reads of large batches, both with and without retries.

A deque with `maxlen` drops its oldest item automatically when you append to a full buffer. A queue can also give each job a turn. Take a job from the front, give it some time, and put unfinished work at the back.

Try saying this out loud. “I take the oldest item from the front and add new work at the back. Each end operation takes constant time.”

## Exercises

### E1 — Process the command queue (easy, ~12 min)

**Goal:** Take entries from the front in arrival order. If an original entry starts with the exact prefix `RETRY:`, append the text after that prefix to the back without executing the entry. When that text reaches the front, execute it as-is, even if it is empty or starts with `RETRY:`. Every original entry gets its own turn, including duplicates. Return a new list in execution order and leave the input alone. Use **O(n)** queue work for `n` original entries, apart from the cost of copying command text.

**Signature:** `def process_commands(commands: list[str]) -> list[str]:`

```python
process_commands(["ZERO", "RETRY:READ", "SAVE"])  # ["ZERO", "SAVE", "READ"]
process_commands(["RETRY:RETRY:READ", "SAVE"])   # ["SAVE", "RETRY:READ"]
process_commands([])                             # []
```

**If you're stuck:**

1. If a command goes to the back, which waiting commands will get a turn before it?
2. Give each queued entry a marker that says whether it came from the original input or from a retry.
3. After taking an entry from the front, check both its marker and its prefix. A retry goes to the back with its marker changed. An executable entry goes into the result.

### E2 — Keep the most recent readings (easy, ~13 min)

**Goal:** Start with an empty history of capacity `maxlen`. Raise `ValueError` if `maxlen < 1`. Each call to `add(x)` stores one integer or floating-point reading and drops the oldest if the history is full. `average()` returns the arithmetic mean of the retained readings as a float and raises `ValueError` if empty. `items()` returns a fresh list ordered oldest to newest.

**Signatures**

```python
class RecentReadings:
    def __init__(self, maxlen: int) -> None: ...
    def add(self, x: float) -> None: ...
    def average(self) -> float: ...
    def items(self) -> list[float]: ...
```

```python
recent = RecentReadings(2)
recent.items()     # []
recent.add(12)
recent.add(6)
recent.add(8)
recent.items()     # [6, 8]
recent.average()   # 7.0
```

**If you're stuck:**

1. With room for two readings, which reading should disappear when the third arrives?
2. Give the instance a deque with `maxlen`. Look up what happens when you append to it while it is full.
3. Make a new list from the deque for `items()`. For the mean, check for an empty deque before dividing the sum by the count.

### E3 — Simulate the bench schedule (medium, ~20 min)

**Goal:** Each job is a pair of a name and a positive integer duration in milliseconds. Put the jobs in a queue in input order. Take the first job and give it up to `slice_ms` milliseconds. If it still needs time, put it at the back with its remaining duration. If it finishes, including exactly at the end of its turn, record its name. Return the names in completion order. Treat equal names as separate jobs and leave the input alone. Raise `ValueError` if the slice or any duration is less than 1, including an invalid slice with no jobs.

**Signature:** `def bench_schedule(jobs: list[tuple[str, int]], slice_ms: int) -> list[str]:`

```python
bench_schedule([("scope", 5), ("meter", 2), ("supply", 4)], 2)  # ["meter", "supply", "scope"]
bench_schedule([("scope", 3)], 5)                             # ["scope"]
bench_schedule([], 2)                                         # []
bench_schedule([], 0)                                         # Raises ValueError
```

**If you're stuck:**

1. After the scope uses its first turn, who should run next?
2. Keep the job name and its remaining time together in each queue entry. Start with the input order.
3. Check the slice and durations before the loop. On each turn, subtract the slice and check what is left. A positive remainder goes back into the queue. A job with no time left goes into the result.

## Explain it out loud

Take a minute before you run the final tests.

1. Say where new work goes and where you take work from. Explain why removing from the front of a list costs more as the list grows.
2. Trace a retry that has two commands behind it. Then trace a buffer of size two when a third reading arrives.
3. Explain how many turns a job of 5 ms needs with 2 ms slices. Say how the amount of work depends on the total number of turns.
4. Give a test where the first job to run finishes last. Explain what happens when a job needs exactly one slice.
