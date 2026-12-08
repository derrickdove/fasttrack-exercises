from __future__ import annotations


class Node:
    """One integer reading and a reference to the next node."""

    def __init__(self, value: int, next: Node | None = None) -> None:
        self.value = value
        self.next = next


def to_list(head: Node | None) -> list[int]:
    """Return the readings in a finite, acyclic chain in order."""
    raise NotImplementedError("E1: read the chain")


def from_list(values: list[int]) -> Node | None:
    """Build a fresh chain in the same order as the readings."""
    raise NotImplementedError("E1: build the chain")


def reverse(head: Node | None) -> Node | None:
    """Reverse a finite, acyclic chain in place and return its new head."""
    raise NotImplementedError("E2: reverse the chain")


def has_cycle(head: Node | None) -> bool:
    """Return whether following next links brings you back to a node."""
    raise NotImplementedError("E3: detect a cycle")


def middle(head: Node | None) -> Node | None:
    """Return the middle node of an acyclic chain, taking the second if even."""
    raise NotImplementedError("E3: find the middle")
