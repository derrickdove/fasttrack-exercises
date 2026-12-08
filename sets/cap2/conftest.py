import ast
from contextlib import contextmanager
import inspect
from pathlib import Path
import runpy
import socket
import sys
from textwrap import dedent
from types import ModuleType

import pytest

from starter import bench_station

SET = Path(__file__).resolve().parent
sys.path.insert(0, str(SET))
LEARNER_TESTS = SET / "tests" / "test_mine.py"
REFERENCE_TESTS = SET / "starter" / "test_cap2_mine.py"
STARTER_MODULE = "starter.bench_station"
OWN_TEST_PREFIX = "test_e3_"
CHECKED_LINES = pytest.StashKey()
TEST_REPORTS = pytest.StashKey()
GATE_FILE = SET / "tests" / "test_e3_station.py"


@pytest.hookimpl(trylast=True)
def pytest_collection_modifyitems(items):
    gate_items = []
    for item in items:
        if isinstance(item, pytest.Function) and item.path == LEARNER_TESTS:
            # Resolve the object before changing the name read by ft_report.
            function = item.obj
            item.originalname = f"test_e3_mine_{function.__name__}"
        if item.path == GATE_FILE and item.name == "test_e3_write_five_tests":
            gate_items.append(item)
    for item in gate_items:
        items.remove(item)
    items.extend(gate_items)


@contextmanager
def _record_lines(filename):
    lines = set()
    previous_trace = sys.gettrace()

    def trace(frame, event, arg):
        previous_local = previous_trace(frame, event, arg) if previous_trace else None
        if frame.f_code.co_filename != filename:
            return previous_local

        def record(frame, event, arg):
            nonlocal previous_local
            if event == "line":
                lines.add(frame.f_lineno)
            if previous_local is not None:
                previous_local = previous_local(frame, event, arg)
            return record

        return record

    sys.settrace(trace)
    try:
        yield lines
    finally:
        sys.settrace(previous_trace)


@pytest.hookimpl(wrapper=True)
def pytest_runtest_call(item):
    if item.path not in (LEARNER_TESTS, REFERENCE_TESTS) or not isinstance(item, pytest.Function):
        return (yield)
    with _record_lines(inspect.unwrap(item.obj).__code__.co_filename) as lines:
        item.stash[CHECKED_LINES] = lines
        return (yield)


@pytest.hookimpl(wrapper=True)
def pytest_runtest_makereport(item):
    report = yield
    if item.path in (LEARNER_TESTS, REFERENCE_TESTS):
        item.stash.setdefault(TEST_REPORTS, []).append(report)
    return report


def _nodes(node):
    """Walk one test body without treating nested definitions as executed code."""
    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda)):
        return
    yield node
    if isinstance(node, (ast.If, ast.While)) and isinstance(node.test, ast.Constant):
        for child in node.body if node.test.value else node.orelse:
            yield from _nodes(child)
        return
    if isinstance(node, ast.IfExp) and isinstance(node.test, ast.Constant):
        yield from _nodes(node.body if node.test.value else node.orelse)
        return
    for child in ast.iter_child_nodes(node):
        yield from _nodes(child)


def _is_tautology(expression):
    if isinstance(expression, ast.Constant):
        return bool(expression.value)
    if isinstance(expression, ast.BoolOp):
        combine = all if isinstance(expression.op, ast.And) else any
        return combine(_is_tautology(value) for value in expression.values)
    if isinstance(expression, ast.Compare):
        left = expression.left
        return (
            not any(isinstance(node, ast.Call) for node in ast.walk(left))
            and all(isinstance(op, (ast.Eq, ast.Is, ast.LtE, ast.GtE)) for op in expression.ops)
            and all(ast.dump(left) == ast.dump(right) for right in expression.comparators)
        )
    return False


def _inspect_behavior(function, arguments=None, active=frozenset(), reached=None):
    try:
        source, first_line = inspect.getsourcelines(function)
        definition = ast.parse(dedent("".join(source))).body[0]
    except (OSError, SyntaxError, TypeError):
        return False, False
    if not isinstance(definition, (ast.FunctionDef, ast.AsyncFunctionDef)):
        return False, False
    results = dict(arguments or {})
    active = active | {function}
    asserts_result = returns_result = False

    def ran(node):
        return reached is None or first_line + node.lineno - 1 in reached

    def resolve(node):
        if isinstance(node, ast.Name):
            return function.__globals__.get(node.id)
        if isinstance(node, ast.Attribute):
            owner = results.get(node.value.id) if isinstance(node.value, ast.Name) else None
            owner = owner or resolve(node.value)
            if isinstance(owner, (ModuleType, type)):
                return getattr(owner, node.attr, None)
        return None

    def is_starter_callable(node):
        target = resolve(node)
        return (
            (inspect.isfunction(target) or isinstance(target, type))
            and target.__module__ == STARTER_MODULE
            and not target.__name__.startswith("_")
        )

    def calls_starter(nodes):
        return any(
            isinstance(node, ast.Call) and ran(node) and is_starter_callable(node.func) for node in nodes
        )

    def uses_result(expression):
        return any(
            (isinstance(node, ast.Call)
             and (is_starter_callable(node.func) or inspect_helper(node)[1]))
            or (isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load) and node.id in results)
            for node in _nodes(expression)
        )

    def checks_result(expression):
        if _is_tautology(expression):
            return False
        if isinstance(expression, ast.BoolOp):
            return any(checks_result(value) for value in expression.values)
        return uses_result(expression)

    def instance_type(expression):
        if isinstance(expression, ast.Name):
            return results.get(expression.id)
        if isinstance(expression, ast.Call):
            constructor = resolve(expression.func)
            if isinstance(constructor, type):
                return constructor
        return None

    def bind(target, value):
        derived = value is not None and checks_result(value)
        constructor = instance_type(value)
        for node in _nodes(target):
            if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store):
                results.pop(node.id, None)
                if derived:
                    results[node.id] = constructor

    def inspect_helper(call):
        helper = resolve(call.func)
        if not inspect.isfunction(helper) or helper in active:
            return False, False
        if helper.__code__.co_filename != function.__code__.co_filename:
            return False, False
        # ponytail: follow direct same-file calls. Add argument expansion if learner tests need it.
        if any(isinstance(arg, ast.Starred) for arg in call.args):
            return False, False
        if any(keyword.arg is None for keyword in call.keywords):
            return False, False
        try:
            bound = inspect.signature(helper).bind(
                *call.args, **{keyword.arg: keyword.value for keyword in call.keywords}
            )
        except TypeError:
            return False, False
        helper_results = {
            name: instance_type(value)
            for name, value in bound.arguments.items()
            if isinstance(value, ast.expr) and checks_result(value)
        }
        return _inspect_behavior(helper, helper_results, active, reached)

    statements = (
        node for statement in definition.body for node in _nodes(statement)
        if isinstance(node, ast.stmt)
    )
    for statement in sorted(statements, key=lambda node: (node.lineno, node.col_offset)):
        if not ran(statement):
            continue
        if isinstance(statement, ast.Assert):
            asserts_result |= checks_result(statement.test)
        if isinstance(statement, ast.Return):
            if statement.value is not None:
                returns_result |= checks_result(statement.value)
            if statement in definition.body:
                break
        if isinstance(statement, ast.Raise) and statement in definition.body:
            break
        if isinstance(statement, ast.Assign):
            for target in statement.targets:
                bind(target, statement.value)
        if isinstance(statement, ast.AnnAssign):
            bind(statement.target, statement.value)
        if isinstance(statement, ast.With):
            for item in statement.items:
                if item.optional_vars is not None:
                    bind(item.optional_vars, item.context_expr)
                call = item.context_expr
                if isinstance(call, ast.Call) and resolve(call.func) is pytest.raises:
                    asserts_result |= calls_starter(
                        node for body in statement.body for node in _nodes(body)
                    )
        if isinstance(statement, ast.Expr):
            if isinstance(statement.value, ast.Yield) and statement.value.value is not None:
                returns_result |= checks_result(statement.value.value)
            if isinstance(statement.value, ast.Call):
                call = statement.value
                if resolve(call.func) is pytest.raises and len(call.args) >= 2:
                    asserts_result |= is_starter_callable(call.args[1])
                asserts_result |= inspect_helper(call)[0]
    return asserts_result, returns_result


def _fixture_results(function, fixtures, active=frozenset()):
    results = {}
    for name in inspect.signature(function).parameters:
        fixture = fixtures.get(name)
        if fixture is not None and fixture not in active:
            dependencies = _fixture_results(fixture, fixtures, active | {fixture})
            if _inspect_behavior(fixture, dependencies)[1]:
                results[name] = None
    return results


def _exclusion_reason(function, collected_name, path, fixtures=None, reached=None):
    if not inspect.isfunction(function) or Path(function.__code__.co_filename).resolve() != path:
        return "define the test in this file"
    if not collected_name.startswith(OWN_TEST_PREFIX) or not function.__name__.startswith(OWN_TEST_PREFIX):
        return "use the test_e3_ name prefix"
    fixture_results = _fixture_results(function, fixtures or {})
    if not _inspect_behavior(function, fixture_results, reached=reached)[0]:
        return "no executed assertion on a starter result or pytest.raises check of a starter call"
    return None


@pytest.fixture
def own_test_gate(request):
    path = REFERENCE_TESTS if REFERENCE_TESTS.is_file() else LEARNER_TESTS
    passed = set()
    excluded = {}
    for item in request.session.items:
        if not isinstance(item, pytest.Function) or item.path != path:
            continue
        function = inspect.unwrap(item.obj)
        name = item.name.split("[", 1)[0]
        reports = item.stash.get(TEST_REPORTS, [])
        problems = [f"{report.when} {report.outcome}" for report in reports if not report.passed]
        if problems or not any(report.when == "call" for report in reports):
            reason = ", ".join(problems) or "test did not run"
        else:
            # Use the fixtures selected by pytest for this item, including overrides.
            fixtures = {
                name: inspect.unwrap(definitions[-1].func)
                for name, definitions in item._fixtureinfo.name2fixturedefs.items()
                if definitions
            }
            reason = _exclusion_reason(
                function, name, path, fixtures, item.stash.get(CHECKED_LINES, set())
            )
        if reason:
            excluded.setdefault(function, []).append(f"{item.name}: {reason}")
        else:
            passed.add(function)

    count = len(passed - excluded.keys())
    if count == 0 and not excluded:
        raise NotImplementedError(
            "Write your own tests in tests/test_mine.py: at least 5 distinct passing test_e3_* functions."
        )
    if count < 5:
        details = "\n".join(
            f"  - {reason}" for reasons in excluded.values() for reason in reasons
        )
        if details:
            details = "\nExcluded tests:\n" + details
        pytest.fail(
            f"Add at least 5 distinct passing test_e3_* functions to tests/test_mine.py. "
            f"Check a starter result or expected exception in each one. Found {count}.{details}",
            pytrace=False,
        )


@pytest.fixture
def own_test_gate_cases(tmp_path):
    path = tmp_path / "example_learner_tests.py"
    path.write_text(dedent("""\
        def test_e3_literal():
            exercise()
            assert True

        def test_e3_self_comparison():
            actual = exercise()
            assert actual == actual

        def test_e3_always_true():
            actual = exercise()
            assert actual == 9 or True

        def test_e3_bound_tautology():
            actual = exercise()
            matches = actual == actual
            assert matches

        def wrong_name():
            assert exercise() == 9

        def assert_expected(actual, expected):
            assert actual == expected

        def assert_itself(actual):
            assert actual == actual

        record = lambda: None

        def test_e3_helper():
            record()
            assert_expected(expected=9, actual=exercise())

        def test_e3_reflexive_helper():
            assert_itself(exercise())

        def test_e3_unrelated_helper():
            exercise()
            assert_expected(9, 9)

        def report_passes(path):
            result = exercise(path)
            return result["status"] == "PASS"

        def test_e3_helper_return():
            assert report_passes("example")

        @pytest.fixture
        def report():
            return exercise("example")

        @pytest.fixture
        def yielded_report(report):
            yield report

        def test_e3_fixture_result(report):
            assert report["status"] == "PASS"

        def test_e3_yielded_fixture_result(yielded_report):
            assert yielded_report["status"] == "PASS"

        def test_e3_literal_dead_branch():
            if False:
                assert exercise("example")["status"] == "PASS"

        def test_e3_dynamic_dead_branch():
            enabled = False
            if enabled:
                assert exercise("example")["status"] == "PASS"
        """), encoding="utf-8")

    def check():
        def exercise(*args):
            return {"status": "PASS"}

        exercise.__module__ = STARTER_MODULE
        examples = runpy.run_path(str(path), init_globals={"exercise": exercise, "pytest": pytest})
        fixtures = {
            name: inspect.unwrap(examples[name]) for name in ("report", "yielded_report")
        }
        for name, collected_name, expected in [
            ("test_e3_literal", "test_e3_literal", False),
            ("test_e3_self_comparison", "test_e3_self_comparison", False),
            ("test_e3_always_true", "test_e3_always_true", False),
            ("test_e3_bound_tautology", "test_e3_bound_tautology", False),
            ("wrong_name", "test_e3_alias", False),
            ("test_e3_helper", "test_wrong_prefix", False),
            ("test_e3_helper", "test_e3_helper", True),
            ("test_e3_reflexive_helper", "test_e3_reflexive_helper", False),
            ("test_e3_unrelated_helper", "test_e3_unrelated_helper", False),
            ("test_e3_helper_return", "test_e3_helper_return", True),
            ("test_e3_fixture_result", "test_e3_fixture_result", True),
            ("test_e3_yielded_fixture_result", "test_e3_yielded_fixture_result", True),
            ("test_e3_literal_dead_branch", "test_e3_literal_dead_branch", False),
            ("test_e3_dynamic_dead_branch", "test_e3_dynamic_dead_branch", False),
        ]:
            function = examples[name]
            reached = None
            if name in ("test_e3_helper_return", "test_e3_literal_dead_branch", "test_e3_dynamic_dead_branch"):
                with _record_lines(function.__code__.co_filename) as reached:
                    function()
            reason = _exclusion_reason(function, collected_name, path, fixtures, reached)
            assert (reason is None) is expected, (
                f"Expected {name} collected as {collected_name} to count = {expected}. "
                f"Exclusion reason: {reason!r}."
            )

    return check


@pytest.fixture
def patch_create_connection(monkeypatch):
    original = socket.create_connection

    def patch(replacement):
        # A direct import keeps its own binding when the socket module is patched.
        for name, value in vars(bench_station).items():
            if value is original:
                monkeypatch.setattr(bench_station, name, replacement)
        monkeypatch.setattr(socket, "create_connection", replacement)

    return patch
