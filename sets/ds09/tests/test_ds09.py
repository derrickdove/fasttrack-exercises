import pytest

from starter.traversal import count_faulty_regions, fewest_hops, reachable


@pytest.mark.parametrize(
    ("wiring", "start", "expected"),
    [
        ({"hub": []}, "hub", {"hub"}),
        ({"hub": ["meter"], "meter": []}, "meter", {"meter"}),
        ({"hub": ["hub", "meter", "meter"], "meter": ["hub"], "probe": []},
         "hub", {"hub", "meter"}),
        ({"hub": ["relay"], "relay": ["meter"], "meter": []},
         "hub", {"hub", "relay", "meter"}),
    ],
)
def test_e1_reachable(wiring, start, expected):
    assert reachable(wiring, start) == expected


@pytest.mark.parametrize("wiring", [{}, {"meter": []}])
def test_e1_missing_start(wiring):
    with pytest.raises(KeyError):
        reachable(wiring, "hub")


@pytest.mark.parametrize(
    ("wiring", "start", "goal", "expected"),
    [
        ({"hub": []}, "hub", "hub", 0),
        ({"hub": ["meter"], "meter": []}, "meter", "hub", None),
        ({"hub": ["hub", "relay", "relay"], "relay": ["hub"], "meter": []},
         "hub", "meter", None),
        ({"hub": ["relay", "meter"], "relay": ["meter"], "meter": []},
         "hub", "meter", 1),
        ({"hub": ["relay"], "relay": ["meter"], "meter": []}, "hub", "meter", 2),
        ({"hub": ["relay", "probe"], "relay": ["loop"], "loop": ["hub", "switch"],
          "switch": ["meter"], "probe": ["fuse"], "fuse": ["meter"], "meter": []},
         "hub", "meter", 3),
        ({"source": ["gate"], "gate": ["bridge"], "bridge": ["sensor"],
          "sensor": ["target"], "target": []}, "source", "target", 4),
        ({"hub": ["relay", "probe"], "relay": ["switch"], "switch": ["meter"],
          "probe": ["meter"], "meter": []}, "hub", "meter", 2),
        ({"hub": ["probe", "relay"], "relay": ["switch"], "switch": ["meter"],
         "probe": ["meter"], "meter": []}, "hub", "meter", 2),
    ],
)
def test_e2_fewest_hops(wiring, start, goal, expected):
    result = fewest_hops(wiring, start, goal)
    assert result == expected and type(result) is type(expected), (
        f"From {start!r} to {goal!r}, expected {expected!r} but got {result!r} "
        f"({type(result).__name__})."
    )


@pytest.mark.parametrize(
    ("wiring", "start", "goal"),
    [
        ({}, "hub", "hub"),
        ({}, "hub", "meter"),
        ({"hub": []}, "hub", "meter"),
        ({"meter": []}, "hub", "meter"),
    ],
)
def test_e2_missing_endpoint(wiring, start, goal):
    with pytest.raises(KeyError):
        fewest_hops(wiring, start, goal)


def test_e2_checks_missing_start_before_goal():
    class Wiring(dict):
        def check_key(self, key):
            assert key != "meter", "Expected a KeyError for the missing start before checking the goal."

        def __contains__(self, key):
            self.check_key(key)
            return super().__contains__(key)

        def __getitem__(self, key):
            self.check_key(key)
            return super().__getitem__(key)

        def get(self, key, default=None):
            self.check_key(key)
            return super().get(key, default)

    with pytest.raises(KeyError):
        fewest_hops(Wiring(), "hub", "meter")


@pytest.mark.parametrize(
    ("grid", "expected"),
    [
        ([], 0),
        (["", ""], 0),
        (["."], 0),
        (["#"], 1),
        (["..", ".."], 0),
        (["#.", ".#"], 2),
        (["##.", ".#.", "..#"], 2),
        (["#.#", "###", "#.#"], 1),
        (["#.#.#"], 3),
        (["#", ".", "#"], 2),
    ],
)
def test_e3_count_faulty_regions(grid, expected):
    original = grid.copy()
    result = count_faulty_regions(grid)
    assert type(result) is int
    assert result == expected
    assert grid == original


@pytest.mark.parametrize("grid", [["#", ""], ["", "#"]])
def test_e3_ragged_board(grid):
    with pytest.raises(ValueError):
        count_faulty_regions(grid)


def counted_wiring(graph):
    work = 0

    class Neighbors(list):
        def charge(self, amount):
            nonlocal work
            work += amount
            assert work <= budget, f"Expanded too many connections ({work} > {budget})"

        def __iter__(self):
            self.charge(1 + len(self))
            return super().__iter__()

        def __reversed__(self):
            self.charge(1 + len(self))
            return super().__reversed__()

        def __getitem__(self, index):
            result = super().__getitem__(index)
            self.charge(len(result) if isinstance(index, slice) else 1)
            return result

    wiring = {node: Neighbors(neighbors) for node, neighbors in graph.items()}
    budget = 2 * (len(wiring) + sum(map(len, wiring.values())))
    return wiring


def shared_wiring():
    branches = [f"branch-{i}" for i in range(1_000)]
    relays = [f"relay-{i}" for i in range(40)]
    sinks = [f"sink-{i}" for i in range(8)]
    graph = {"hub": branches, "isolated": []}
    graph.update((node, relays) for node in branches)
    graph.update((node, sinks) for node in relays)
    graph.update((node, []) for node in sinks)
    return counted_wiring(graph)


def test_e1_shared_connections_have_linear_work():
    wiring = shared_wiring()
    assert reachable(wiring, "hub") == set(wiring) - {"isolated"}


def test_e2_shared_connections_have_linear_work():
    wiring = shared_wiring()
    assert fewest_hops(wiring, "hub", "isolated") is None


def wide_wiring():
    leaves = [f"leaf-{index}" for index in range(10_000)]
    graph = dict.fromkeys(leaves, [])
    graph["hub"] = leaves
    graph["isolated"] = []
    return counted_wiring(graph)


def test_e1_wide_frontier():
    wiring = wide_wiring()
    result = reachable(wiring, "hub")
    assert isinstance(result, set), f"Expected a set of reachable instruments, got {type(result).__name__}."
    expected = set(wiring) - {"isolated"}
    assert result == expected, "Expected every leaf and the hub, with the isolated node excluded."


def test_e2_wide_frontier():
    result = fewest_hops(wide_wiring(), "hub", "isolated")
    assert result is None, f"Expected no route to the isolated node, got {result!r}."


@pytest.mark.parametrize("dense", [True, False])
def test_e3_large_board_has_linear_work(dense):
    size = 300
    reads = 0
    budget = 12 * size * size

    class Row(str):
        def charge(self, amount):
            nonlocal reads
            reads += amount
            assert reads <= budget, f"Read too many board cells ({reads} > {budget})"

        def __getitem__(self, index):
            result = super().__getitem__(index)
            self.charge(len(result))
            return result

        def __iter__(self):
            self.charge(len(self))
            return iter(str(self))

    if dense:
        grid = [Row("#" * size) for _ in range(size)]
        expected = 1
    else:
        grid = [Row(("#." if row % 2 == 0 else ".#") * (size // 2)) for row in range(size)]
        expected = size * size // 2
    assert count_faulty_regions(grid) == expected
