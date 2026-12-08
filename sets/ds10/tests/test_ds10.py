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
                assert reads <= budget, f"Expected at most {budget} next-link reads, got {reads}."
            return super().__getattribute__(name)

    return make_chain(values, CountedNode)


def test_e1_to_list_reads_links_linearly():
    values = list(range(20_000))
    head, _ = make_counted_chain(values, reads_per_node=4)
    assert to_list(head) == values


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


def test_e1_from_list_reads_input_linearly():
    size = 20_000
    reads = 0

    class CountedValues(list):
        def charge(self, count):
            nonlocal reads
            reads += count
            assert reads <= 8 * size, (
                f"Read {reads:,} values for {size:,} nodes. Build the chain in one pass."
            )

        def __iter__(self):
            self.charge(len(self))
            return super().__iter__()

        def __reversed__(self):
            self.charge(len(self))
            return super().__reversed__()

        def __getitem__(self, index):
            result = super().__getitem__(index)
            self.charge(len(result) if isinstance(index, slice) else 1)
            return result

    values = CountedValues(range(size))
    node = from_list(values)
    for expected in range(size):
        assert isinstance(node, Node), f"Expected a node for reading {expected}, got {node!r}."
        assert node.value == expected, f"Expected reading {expected}, got {node.value!r}."
        node = node.next
    assert node is None, "Expected the chain to end after the final reading."


def _measure_peak(call, *args):
    if tracemalloc.is_tracing():
        return call(*args), None

    tracemalloc.start()
    try:
        tracemalloc.reset_peak()
        baseline, _ = tracemalloc.get_traced_memory()
        result = call(*args)
        _, peak = tracemalloc.get_traced_memory()
        return result, peak - baseline
    finally:
        tracemalloc.stop()


def _check_peak_growth(operation, small, large):
    if small is not None and large is not None:
        assert large <= small + 16_384, (
            f"Peak extra memory for {operation.__name__} grew from {small:,} to {large:,} bytes. "
            "Follow links with a few node references."
        )


@pytest.mark.parametrize("values", [[], [7], [12, -2, 7], [5, 5]])
def test_e2_reverse_reuses_nodes(values):
    head, nodes = make_chain(values)

    current = reverse(head)
    for expected, value in zip(reversed(nodes), reversed(values)):
        assert current is expected
        assert current.value == value
        current = current.next
    assert current is None


def test_e2_reverse_uses_linear_reads_and_constant_space():
    reverse(make_chain(range(32))[0])

    def measure(size):
        head, nodes = make_counted_chain(range(size), reads_per_node=8)
        current, peak = _measure_peak(reverse, head)
        for expected in reversed(nodes):
            assert current is expected, (
                f"Expected the original node with reading {expected.value}, "
                f"got {getattr(current, 'value', None)!r}."
            )
            current = current.next
        assert current is None, "Expected the reversed chain to end after the original head."
        return peak

    _check_peak_growth(reverse, measure(2_000), measure(20_000))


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
    head, nodes = make_chain(range(32))
    if cyclic:
        nodes[-1].next = nodes[-2]
    has_cycle(head)

    def measure(size):
        head, nodes = make_counted_chain(range(size), reads_per_node=8)
        if cyclic:
            nodes[-1].next = nodes[-2]
        result, peak = _measure_peak(has_cycle, head)
        assert result is cyclic, f"Expected cycle detection to return {cyclic}, got {result!r}."
        return peak

    _check_peak_growth(has_cycle, measure(2_000), measure(20_000))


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


def test_e3_middle_uses_linear_reads_and_constant_space():
    middle(make_chain(range(32))[0])

    def measure(size):
        head, nodes = make_counted_chain(range(size), reads_per_node=8)
        expected = nodes[len(nodes) // 2]
        result, peak = _measure_peak(middle, head)
        assert result is expected, (
            f"Expected the original middle node with reading {expected.value}, "
            f"got {getattr(result, 'value', None)!r}."
        )
        return peak

    _check_peak_growth(middle, measure(2_000), measure(20_000))
