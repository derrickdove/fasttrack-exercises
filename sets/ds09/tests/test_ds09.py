from pathlib import Path
import subprocess
import sys
from textwrap import dedent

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
    with pytest.raises(KeyError) as error:
        reachable(wiring, "hub")
    assert error.value.args == ("hub",)


@pytest.mark.parametrize(
    ("wiring", "start", "goal", "expected"),
    [
        ({"hub": []}, "hub", "hub", 0),
        ({"hub": ["meter"], "meter": []}, "meter", "hub", None),
        ({"hub": ["hub", "relay", "relay"], "relay": ["hub"], "meter": []},
         "hub", "meter", None),
        ({"hub": ["relay"], "relay": ["meter"], "meter": []}, "hub", "meter", 2),
        ({"hub": ["relay", "probe"], "relay": ["switch"], "switch": ["meter"],
          "probe": ["meter"], "meter": []}, "hub", "meter", 2),
        ({"hub": ["probe", "relay"], "relay": ["switch"], "switch": ["meter"],
         "probe": ["meter"], "meter": []}, "hub", "meter", 2),
    ],
)
def test_e2_fewest_hops(wiring, start, goal, expected):
    result = fewest_hops(wiring, start, goal)
    assert result == expected
    assert type(result) is type(expected)


@pytest.mark.parametrize(
    ("wiring", "start", "goal", "missing"),
    [
        ({}, "hub", "hub", "hub"),
        ({}, "hub", "meter", "hub"),
        ({"hub": []}, "hub", "meter", "meter"),
        ({"meter": []}, "hub", "meter", "hub"),
    ],
)
def test_e2_missing_endpoint(wiring, start, goal, missing):
    with pytest.raises(KeyError) as error:
        fewest_hops(wiring, start, goal)
    assert error.value.args == (missing,)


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


def counted_wiring():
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

    branches = [f"branch-{i}" for i in range(1_000)]
    relays = [f"relay-{i}" for i in range(40)]
    sinks = [f"sink-{i}" for i in range(8)]
    wiring = {"hub": Neighbors(branches), "isolated": Neighbors()}
    wiring.update((node, Neighbors(relays)) for node in branches)
    wiring.update((node, Neighbors(sinks)) for node in relays)
    wiring.update((node, Neighbors()) for node in sinks)
    budget = 2 * (len(wiring) + sum(map(len, wiring.values())))
    return wiring


def test_e1_shared_connections_have_linear_work():
    wiring = counted_wiring()
    assert reachable(wiring, "hub") == set(wiring) - {"isolated"}


def test_e2_shared_connections_have_linear_work():
    wiring = counted_wiring()
    assert fewest_hops(wiring, "hub", "isolated") is None


def check_wide_frontier(exercise):
    child_code = dedent("""
        import sys
        from time import process_time

        from starter.traversal import fewest_hops, reachable

        leaves = [f"leaf-{i}" for i in range(250_000)]
        wiring = dict.fromkeys(leaves, [])
        wiring["hub"] = leaves
        wiring["isolated"] = []
        if sys.argv[1] == "reachable":
            search, args, expected = reachable, ("hub",), set(leaves) | {"hub"}
        else:
            search, args, expected = fewest_hops, ("hub", "isolated"), None

        try:
            started = process_time()
            result = search(wiring, *args)
            elapsed = process_time() - started
        except NotImplementedError as error:
            print(error)
            sys.exit(2)

        assert result == expected, "Incorrect result on a wide graph"
        print(f"{elapsed:.6f} s CPU")
        assert elapsed <= 4.0, f"Wide traversal used {elapsed:.3f} s CPU (budget: 4 s)"
    """)
    try:
        result = subprocess.run(
            [sys.executable, "-B", "-c", child_code, exercise],
            cwd=Path(__file__).resolve().parents[1],
            capture_output=True,
            text=True,
            timeout=30,
        )
    except subprocess.TimeoutExpired:
        pytest.fail("Wide traversal did not finish within the 30 s watchdog.", pytrace=False)

    if result.returncode == 2:
        raise NotImplementedError(result.stdout.strip())
    assert result.returncode == 0, result.stderr.strip()


def test_e1_wide_frontier():
    check_wide_frontier("reachable")


def test_e2_wide_frontier():
    check_wide_frontier("fewest_hops")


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
