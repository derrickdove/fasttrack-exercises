# ds10 — Follow links between bench readings

**Time:** about 45 minutes (3 exercises) · **Read first:** the ds10 Read First page in your tracker · **You edit:** `starter/linked_lists.py`

## What you're building

A test bench stores integer readings in a chain. Each node holds one reading and a link to the next node. Write helpers to read and build the chain, reverse the order for replay, and check whether a bad link would make the bench loop forever.

## How this works

1. Open `sets/ds10/starter/linked_lists.py`. Replace the `raise NotImplementedError(...)` line for the exercise you're working on. Keep its function signature and docstring. Leave `tests/` as supplied.
2. Press **Ctrl+Shift+B → Test: ds10** or run `bash tools/run.sh ds10` from the repository folder. In Windows PowerShell, run `powershell -NoProfile -ExecutionPolicy Bypass -File tools\run.ps1 ds10`. Expect `Exercises: 0 / 3 passed` at first. Rerun after each exercise.
3. Report **all pass / partial / stuck** in the tracker.

## New idea

A **linked list** starts at a node called the **head**. Each `Node` has a `value` and a `next` reference. A tail node has `next = None`. An empty chain has `head = None`. To walk the chain, start at the head and advance a variable with `current = current.next` until it reaches `None`.

Let `n` be the number of distinct nodes you can reach. If you restart at the head to read each position, you take `0 + 1 + ... + (n - 1)` link steps on a finite chain. That's **O(n²)** time. A single walk takes **O(n)** time and uses **O(1) extra space** apart from any output you create.

Changing `current` moves your walking reference. Assigning to `current.next` changes the chain itself. Compare references with `is` to tell whether they point to the same node, even when several nodes have equal readings.

In c10, you saw how a C++ `std::unique_ptr` can own the next node in a chain, while Python manages the lifetime of nodes through ordinary references.

## Exercises

### E1 — Read and build a chain (easy, ~12 min)

**Goal:** Return the readings from a finite, acyclic chain in order, and build a fresh chain from a list of integers in that same order. Preserve repeated readings. Leave both inputs unchanged. An empty chain reads as `[]`, and an empty list builds as `None`. Give each direction **O(n)** time.

**Signatures:**

```python
def to_list(head: Node | None) -> list[int]:
def from_list(values: list[int]) -> Node | None:
```

```python
to_list(Node(12, Node(-2, Node(12))))  # [12, -2, 12]
from_list([12, -2])                   # Node(12) → Node(-2) → None
to_list(None)                         # []
from_list([])                         # None
```

**If you're stuck:**

1. What tells you that you've reached the end of a chain?
2. While reading, collect the values in order. While building, think about how to add a new node at the front of a chain you already have.
3. For reading, append the current value before moving to its next node. For building, start with no head and take the input values from last to first, making each new node point to the head you have so far.

### E2 — Reverse the chain for replay (easy, ~13 min)

**Goal:** Reverse a finite, acyclic chain by rewiring the original nodes. Return its new head. Return `None` for an empty chain and the same node for a one-node chain. Use **O(n)** time and **O(1)** extra space.

**Signature:** `def reverse(head: Node | None) -> Node | None:`

```python
first = Node(12, Node(-2, Node(7)))
new_head = reverse(first)  # original nodes now link as 7 → -2 → 12 → None
first.next                # None
reverse(None)             # None
```

**If you're stuck:**

1. Once you change a node's next link, where can you find the old next node?
2. Keep one reference to the reversed part and one to the node you're about to move.
3. Save the current node's old next link. Point the current node back at the reversed part, then move the two references forward. The front of the reversed part is your answer at the end.

### E3 — Find the middle and check for a loop (medium, ~20 min)

**Goal:** Return `True` if following next links ever revisits a node and `False` if it reaches `None`. For a finite, acyclic chain, return the middle node itself, choosing the second middle when the length is even. Both functions leave links alone and use one slow and one fast reference for **O(n)** time and **O(1)** extra space. For an empty chain, cycle detection returns `False` and the middle is `None`. Pass a chain that might loop to `has_cycle` first.

**Signatures:**

```python
def has_cycle(head: Node | None) -> bool:
def middle(head: Node | None) -> Node | None:
```

```python
second = Node(9)
first = Node(9, second)
middle(first) is second   # True
has_cycle(first)          # False, the equal readings are in different nodes
second.next = first
has_cycle(first)          # True
```

**If you're stuck:**

1. If one reference takes two steps for every step of the other, where is the slower one when the faster one runs out of links?
2. Start both at the head. Check that the fast reference can take two steps before advancing the pair.
3. For the cycle check, compare node identity after moving the pair. If the fast reference runs out of steps first, there is no cycle. For the middle of a finite chain, return where the slow reference ended up.

## Explain it out loud

Take a minute before you run the final tests.

1. Clarify which functions accept a cycle and which middle to pick for an even-length chain.
2. Show which link you save before rewiring it in E2. Say what each of your references points to after a step.
3. Give the time and extra space for all three exercises. Count the returned list and newly built nodes as output space.
4. Walk through an empty chain, a single node that points to itself, and two different nodes holding the same reading.
