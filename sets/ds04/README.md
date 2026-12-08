# ds04 — Match commands and track readings with stacks

**Time:** about 45 minutes (3 exercises) · **Read first:** the ds04 Read First page in your tracker · **You edit:** `starter/stacks.py`

## What you're building

A test bench runs instrument commands and collects readings. Write helpers that check command brackets, track the smallest reading still on a stack, and find how long each reading waits for a higher one.

## How this works

1. Open `sets/ds04/starter/stacks.py`. Replace the `raise NotImplementedError(...)` lines for the exercise you're working on. For E2, also replace the `pass` in `__init__` to start with an empty stack. Keep the signatures and docstrings. Leave `tests/` as supplied.
2. Press **Ctrl+Shift+B → Test: ds04** or run `bash tools/run.sh ds04` from the repository folder. In Windows PowerShell, run `powershell -NoProfile -ExecutionPolicy Bypass -File tools\run.ps1 ds04`. Expect `Exercises: 0 / 3 passed` at first. Rerun after each exercise.
3. Report **all pass / partial / stuck** in the tracker.

## New idea

A stack gives you back the last item you put in. With a Python list, use `stack.append(x)` to push, `stack.pop()` to remove the top, and `stack[-1]` to look at the top. Handle an empty stack before looking at or removing its top unless an `IndexError` is what you want.

To find a later higher reading, you could look right from each index. On descending input you check all `n × (n - 1) / 2` pairs. That's **O(n²) time**.

A **monotonic stack** keeps readings in order as you scan. In E3, keep indexes whose readings are still waiting. The readings on the stack go from larger to smaller or equal. A new reading can resolve several of those indexes. Each index goes on the stack once and comes off at most once, so the whole scan takes **O(n) time** and **O(n) extra space**. E3 includes a timed check with 100,000 descending readings.

Try saying this out loud. “Each index is an unanswered question. I only push it once and can only pop it once, so even if one reading pops several indexes, the total work is linear.”

## Exercises

### E1 — Match command brackets (easy, ~12 min)

**Goal:** Return `True` if the pairs `()`, `[]` and `{}` match and nest correctly in the command. Ignore all other characters. An empty command is balanced. Use a stack for **O(n) time**.

**Signature:** `def brackets_balanced(command: str) -> bool:`

```python
brackets_balanced("READ[ch1]{range(10)}")  # True
brackets_balanced("READ([ch1)]")          # False
brackets_balanced("")                     # True
```

**If you're stuck:**

1. When you reach a closing bracket, which earlier opening bracket should it match?
2. Keep a stack of opening brackets that still need a match. Look at its top when you get a closing bracket.
3. A closing bracket needs a top of the matching type. Remove it when it matches. At the end, check whether any opener is still waiting.

### E2 — Track the smallest reading on a stack (easy, ~13 min)

**Goal:** Start with an empty stack of integers. Push adds a reading, pop removes and returns the latest reading, top returns it without removing it, and current_min returns the smallest reading still present. Each operation takes **O(1) time** (amortized for list-end updates). Raise `IndexError` for pop, top or current_min on an empty stack.

**Signatures:** `MinStack()` with `push(x: int) -> None`, `pop() -> int`, `top() -> int` and `current_min() -> int`.

```python
stack = MinStack()
stack.push(8)
stack.push(-2)
stack.push(-2)
stack.top()          # -2
stack.pop()          # -2
stack.current_min()  # -2
stack.pop()          # -2
stack.current_min()  # 8
```

**If you're stuck:**

1. If the top reading is the only copy of the minimum, what information will you need after popping it?
2. Store the minimum at each depth as you push. You can use one list of pairs.
3. Pair the new value with the smaller of itself and the previous minimum. On an empty stack, use the value itself. After popping a pair, the new top pair already has the minimum you need.

### E3 — Find the wait for higher readings (medium, ~20 min)

**Goal:** For each index `i`, find the first later index `j` where `readings[j] > readings[i]` and store `j - i` at answer index `i`. Leave that slot at `0` if there is no such reading. Equal readings don't count. Readings can be any floats except NaN. Leave the input unchanged. Use a monotonic stack for **O(n) time**.

**Signature:** `def days_until_higher(readings: list[float]) -> list[int]:`

```python
days_until_higher([2.5, 1.0, 1.0, 3.0])  # [3, 2, 1, 0]
days_until_higher([3.0, 2.0, 1.0])       # [0, 0, 0]
days_until_higher([])                    # []
```

**If you're stuck:**

1. As you reach each new reading, which earlier readings can stop waiting?
2. Keep indexes on a stack so you can look up their readings and tell how far back they were.
3. Start the answer with zeros. While the current reading is higher than the reading at the top index, pop that index and fill its gap. Then save the current index on the stack.

## Explain it out loud

Take a minute before you run the final tests.

1. Clarify how to handle non-bracket characters, an empty stack and equal readings.
2. Say what each stack holds and what a pop means. Give the time and extra space for E1 and E3 and the cost of each operation in E2.
3. Predict what happens for a crossed bracket pair, two copies of the minimum and a descending list of readings.
4. Give a test where one reading resolves several waiting indexes. Say why you still do only linear work.
