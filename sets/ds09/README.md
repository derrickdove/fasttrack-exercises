# ds09 — Trace wiring and find faulty regions

**Time:** about 45 minutes (3 exercises) · **Read first:** the ds09 Read First page in your tracker · **You edit:** `starter/traversal.py`

## What you're building

A test bench sends commands along one-way connections between instruments. Write helpers that find where a command can go, find how many hops it takes, and count separate patches of faults on a board map.

## How this works

1. Open `sets/ds09/starter/traversal.py`. Replace the `raise NotImplementedError(...)` line for the exercise you're working on. Keep its function signature and docstring. Leave `tests/` as supplied.
2. Press **Ctrl+Shift+B → Test: ds09** or run `bash tools/run.sh ds09` from the repository folder. In Windows PowerShell, run `powershell -NoProfile -ExecutionPolicy Bypass -File tools\run.ps1 ds09`. Expect `Exercises: 0 / 3 passed` at first. Rerun after each exercise.
3. Report **all pass / partial / stuck** in the tracker.

## New idea

A graph is a collection of nodes and connections. In a wiring map, each key names an instrument and its list gives the instruments it can send to directly. Every instrument has a key, even if its list is empty. Each connection takes one hop.

A cycle can send you back to an instrument you've already seen. Keep a set called `seen`. Mark the start when you put it in your queue or stack. When you discover a new neighbor, mark it as you add it so no other connection can add the same neighbor again.

**Breadth-first search (BFS)** uses a queue. With a `collections.deque`, add to the back with `append` and take from the front with `popleft`. The queue processes nodes in order of distance from the start, so the first discovery gives the shortest number of hops. With a list, taking from the front shifts remaining items each time and can cost O(V²) across a wide search.

**Depth-first search (DFS)** follows a branch before coming back for other branches. A list with `append` and `pop` works as a stack. Recursive DFS marks a node before calling itself on its neighbors. Use an explicit stack or a BFS queue when a large region can exceed Python's recursion limit.

With `V` instruments and `E` connections, either search takes **O(V + E) average time** and **O(V) extra space**. A board with `R` rows and `C` columns has at most four neighbors per cell, so a full scan and traversal take **O(R × C) average time** and **O(R × C) extra space** for a nonempty board. The tests count adjacency work on graphs and cell reads on 300 × 300 boards. Wide graph tests also count adjacency work when the hub has thousands of immediate neighbors.

## Exercises

### E1 — Find where a command can go (easy, ~12 min)

**Goal:** Return the set of instruments reachable from `start`, including `start`. Follow each connection in its listed direction. Raise `KeyError` if `start` is absent.

**Signature:** `def reachable(wiring: dict[str, list[str]], start: str) -> set[str]:`

```python
reachable({"hub": ["meter"], "meter": []}, "hub")  # {"hub", "meter"}
reachable({"hub": ["meter"], "meter": []}, "meter")  # {"meter"}
reachable({}, "hub")  # Raises KeyError
```

**If you're stuck:**

1. If the meter sends a command back to the hub, what tells you that the hub is already accounted for?
2. Keep a stack or queue of instruments whose outgoing connections you still need to inspect.
3. Check that the start exists. Put it in both the work list and the set. For each neighbor, add it to both only on first discovery. Return the set when there's no work left.

### E2 — Find the shortest route (easy, ~13 min)

**Goal:** Return the fewest hops from `start` to `goal`, or `None` if no route exists. Return `0` when both names refer to the same instrument. Raise `KeyError` if either name is absent, checking `start` first.

**Signature:** `def fewest_hops(wiring: dict[str, list[str]], start: str, goal: str) -> int | None:`

```python
fewest_hops({"hub": ["relay", "meter"], "relay": ["meter"], "meter": []}, "hub", "meter")  # 1
fewest_hops({"hub": ["meter"], "meter": []}, "meter", "hub")  # None
fewest_hops({"hub": []}, "hub", "hub")  # 0
```

**If you're stuck:**

1. Which instruments should you check first, ones one hop away or ones two hops away?
2. Use a queue. Store each instrument with the number of hops it took to discover it.
3. Check both endpoints. Queue the start with distance zero. When you take an instrument from the queue, check for the goal. Mark each new neighbor and queue it with the current distance plus one.

### E3 — Count separate faulty regions (medium, ~20 min)

**Goal:** Count the regions of `#` cells in a rectangular board of `#` and `.`. A fault touches another fault only above, below, left or right. Empty boards and boards with zero columns return `0`. Raise `ValueError` for rows of unequal lengths. Leave the input unchanged.

**Signature:** `def count_faulty_regions(grid: list[str]) -> int:`

```python
count_faulty_regions(["##.", ".#.", "..#"])  # 2
count_faulty_regions(["..", ".."])  # 0
count_faulty_regions([])  # 0
count_faulty_regions(["#", ""])  # Raises ValueError
```

**If you're stuck:**

1. If you start at a fault, how can you find every fault in its patch?
2. Scan the board row by row. Start a search only when you find a fault that no earlier search discovered.
3. Count one region at each new start. Use an explicit stack or a queue and check the four adjacent coordinates against the board bounds. Mark each faulty coordinate when you add it so future searches can skip it.

## Explain it out loud

Take a minute before you run the final tests.

1. Clarify whether wires are one-way, whether all hops cost the same, and whether diagonal cells touch.
2. Say what the queue, stack and set remember. Give the time and extra space for each search.
3. Predict what happens with an absent start, equal endpoints, a wiring cycle and an empty board.
4. Give a wiring map where one route is longer than another. Give a board where two faults touch only at a corner.
