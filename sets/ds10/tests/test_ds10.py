from pathlib import Path
import subprocess
import sys
from textwrap import dedent
import tracemalloc

import pytest

from starter.linked_lists import Node, from_list, has_cycle, middle, reverse, to_list


def make_chain(values, node_type=Node):
    nodes = [node_type(value) for value in values]
    for previous, following in zip(nodes, nodes[1:]):
        previous.next = following
    head = nodes[0] if nodes else None
    return head, nodes


@pytest.mark.parametrize("values", [[], [7], [12, -2, 7], [0, -2, 0]])
def test_e1_to_list(values):
    head, nodes = make_chain(values)

    assert to_list(head) == values
    for previous, following in zip(nodes, nodes[1:]):
        assert previous.next is following
    if nodes:
        assert nodes[-1].next is None


def make_counted_chain(values, reads_per_node):
    reads = 0
    budget = reads_per_node * len(values)

    class CountedNode(Node):
        def __getattribute__(self, name):
            if name == "next":
                nonlocal reads
                reads += 1
                assert reads <= budget, f"Read too many next links ({reads} > {budget})"
            return super().__getattribute__(name)

    return make_chain(values, CountedNode)


def test_e1_to_list_reads_links_linearly():
    values = list(range(20_000))
    head, _ = make_counted_chain(values, reads_per_node=4)
    assert to_list(head) == values


def test_e1_to_list_avoids_quadratic_copying():
    child_code = dedent("""
        import sys
        from time import perf_counter

        from starter.linked_lists import Node, to_list

        values = list(range(85_000))
        head = None
        for value in reversed(values):
            head = Node(value, head)

        try:
            started = perf_counter()
            result = to_list(head)
            elapsed = perf_counter() - started
        except NotImplementedError as error:
            print(error)
            sys.exit(2)

        assert result == values, "Readings are out of order"
        print(f"{elapsed:.6f} s")
        assert elapsed <= 1.0, f"Reading the chain used {elapsed:.3f} s (budget: 1 s)"
    """)
    try:
        result = subprocess.run(
            [sys.executable, "-B", "-c", child_code],
            cwd=Path(__file__).resolve().parents[1],
            capture_output=True,
            text=True,
            timeout=30,
        )
    except subprocess.TimeoutExpired:
        pytest.fail("Reading the chain did not finish within the 30 s watchdog.", pytrace=False)

    if result.returncode == 2:
        raise NotImplementedError(result.stdout.strip())
    assert result.returncode == 0, result.stderr.strip()


@pytest.mark.parametrize("values", [[], [7], [12, -2, 7], [0, -2, 0]])
def test_e1_from_list(values):
    original = values.copy()

    current = from_list(values)
    other = from_list(values)
    assert values == original
    for expected in original:
        assert isinstance(current, Node)
        assert isinstance(other, Node)
        assert current.value == other.value == expected
        assert current is not other
        current = current.next
        other = other.next
    assert current is other is None


@pytest.mark.parametrize("values", [[], [7], [12, -2, 7], [5, 5]])
def test_e2_reverse_reuses_nodes(values):
    head, nodes = make_chain(values)

    current = reverse(head)
    for expected, value in zip(reversed(nodes), reversed(values)):
        assert current is expected
        assert current.value == value
        current = current.next
    assert current is None


@pytest.mark.parametrize("values", [[], [7], [12, -2, 7], [5, 5, 5, 5]])
def test_e3_has_cycle_on_acyclic_chain(values):
    head, nodes = make_chain(values)

    assert has_cycle(head) is False
    for previous, following in zip(nodes, nodes[1:]):
        assert previous.next is following
    if nodes:
        assert nodes[-1].next is None


@pytest.mark.parametrize(("values", "loop_start"), [([7], 0), ([4, 9], 0), ([4, 9, 9, 2], 1)])
def test_e3_has_cycle_on_malformed_chain(values, loop_start):
    head, nodes = make_chain(values)
    nodes[-1].next = nodes[loop_start]

    assert has_cycle(head) is True
    for previous, following in zip(nodes, nodes[1:]):
        assert previous.next is following
    assert nodes[-1].next is nodes[loop_start]


@pytest.mark.parametrize("cyclic", [False, True])
def test_e3_has_cycle_uses_linear_reads_and_constant_space(cyclic):
    head, nodes = make_counted_chain(range(20_000), reads_per_node=8)
    if cyclic:
        nodes[-1].next = nodes[-2]

    tracemalloc.start()
    try:
        result = has_cycle(head)
        _, peak = tracemalloc.get_traced_memory()
    finally:
        tracemalloc.stop()

    assert result is cyclic
    assert peak < 64 * 1024, f"Cycle check allocated {peak} B (budget: 64 KiB)"


@pytest.mark.parametrize(
    ("values", "middle_index"),
    [
        ([], None),
        ([7], 0),
        ([9, 9], 1),
        ([12, -2, 7], 1),
        ([5, 5, 5, 5], 2),
    ],
)
def test_e3_middle_returns_original_node(values, middle_index):
    head, nodes = make_chain(values)
    expected = nodes[middle_index] if middle_index is not None else None

    assert middle(head) is expected
    for previous, following in zip(nodes, nodes[1:]):
        assert previous.next is following
    if nodes:
        assert nodes[-1].next is None
