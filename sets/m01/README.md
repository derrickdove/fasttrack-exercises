# m01 — Simulate a bench probe on a grid

**Timed: set a 30-minute timer before you read the exercises. Narrate out loud as if an interviewer is listening.**

**Time:** about 45 minutes (30 timed, then debrief and test) · **Read first:** the m01 Read First page in your tracker · **You edit:** `starter/probe.py`

## What you're building

A test bench sends a string of commands to move a probe head between instruments on a square grid. Write helpers that report where the probe ends, flag when it leaves the safe area, and tell whether repeating a command string keeps it near home.

## How this works

1. Open `sets/m01/starter/probe.py`. Replace the `raise NotImplementedError(...)` line for the exercise you're working on. Keep its function signature and docstring. Leave `tests/` as supplied.
2. Press **Ctrl+Shift+B → Test: m01** or run `bash tools/run.sh m01` from the repository folder. In Windows PowerShell, run `powershell -NoProfile -ExecutionPolicy Bypass -File tools\run.ps1 m01`. Expect `Exercises: 0 / 3 passed` at first. Rerun after each exercise.
3. Report **all pass / partial / stuck** in the tracker.

## New idea

The probe has a position `(x, y)` and a heading. East increases `x` and north increases `y`. A direction vector says how one step changes the two coordinates. For example, heading west means a forward step adds `(-1, 0)`. A turn changes the heading and leaves the position alone.

Track the current state as you scan the commands. It takes the same amount of work to update that state for each command. Aim for **O(n) time** and **O(1) extra space**, where `n` is the length of the command string.

In every exercise, the probe starts at `(0, 0)` facing north. Commands are uppercase. `F` moves one step forward, `L` turns 90 degrees left, and `R` turns 90 degrees right. For any other character you read, raise `ValueError` with a message that names the character and its zero-based index.

## Exercises

### E1 — Report the final position (easy, ~7 min)

**Goal:** Read all the commands and return the final `(x, y)` as a tuple. An empty string leaves the probe at home.

**Signature:** `def final_position(commands: str) -> tuple[int, int]:`

```python
final_position("FFRF")  # (1, 2)
final_position("LF")    # (-1, 0)
final_position("")      # (0, 0)
```

**If you're stuck:**

1. What does the probe need to remember before it reads the next command?
2. Put the four heading vectors in clockwise order starting at north. Use `enumerate` to track the command index for errors.
3. Use a heading index in that list. A right turn adds one and a left turn subtracts one. Wrap with `% 4`, and add the selected vector to `(x, y)` on a forward command.

### E2 — Flag the first step outside the safe area (easy, ~8 min)

**Goal:** Return the zero-based index of the first command after which `abs(x) > limit` or `abs(y) > limit`. A coordinate on the edge is safe. Return `None` if the probe stays inside. Raise `ValueError` for a negative limit before reading any commands. Stop reading when you find an exit, so later characters are ignored.

**Signature:** `def first_out_of_bounds(commands: str, limit: int) -> int | None:`

```python
first_out_of_bounds("RFFF", 2)  # 3
first_out_of_bounds("FF", 2)    # None
first_out_of_bounds("LF", 0)    # 1
first_out_of_bounds("", -1)     # Raises ValueError
```

**If you're stuck:**

1. When can you first tell that the probe has left the safe area?
2. Reuse the state update from E1. Check both coordinates after each command.
3. Check the limit before starting. Use `enumerate` and return the current index on the first strict boundary crossing. Return `None` if the loop finishes.

### E3 — Tell whether the probe stays near home (medium, ~15 min)

**Goal:** Imagine repeating the same command string forever. Each repetition starts where the previous one finished, with the same heading it finished with. Return `True` if there is some fixed distance from home that the probe never exceeds. Return `False` if it can get arbitrarily far away. Read the entire string to check for bad commands. An empty string keeps the probe at home.

**Signature:** `def stays_near_home(commands: str) -> bool:`

```python
stays_near_home("FF")    # False
stays_near_home("FR")    # True
stays_near_home("FRRRR") # False
stays_near_home("")      # True
```

**If you're stuck:**

1. Sketch the first few passes for `"FF"` and `"FR"`. What changes between passes?
2. Run one pass and record its final position and heading. How would starting the next pass with a different heading affect its displacement?
3. Use the position and heading after one pass to sketch the displacement of each later pass. When the heading first returns to north, where has the probe moved overall?

## Explain it out loud

Take a minute before you run the final tests.

1. Restate the starting point and heading. Clarify which way the axes run, what counts as leaving the safe area, and when a bad character is reported.
2. Describe the state you update for each command. Give the time and extra space for each exercise in terms of the number of commands.
3. Trace a forward move after a left turn and a route that touches the edge, then crosses it.
4. Describe what you'd test for an empty string, a bad command, and a route that repeats.

## Debrief

When the timer ends, write down what you clarified, where you got stuck, your time and extra-space complexity, and the tests you'd add. Then run the tests, use the hints if needed, and finish the set.
