import ast
import inspect
from pathlib import Path
import sys
from textwrap import dedent
from types import ModuleType

import pytest

SET = Path(__file__).resolve().parent
sys.path.insert(0, str(SET))
LEARNER_TESTS = SET / "tests" / "test_mine.py"
REFERENCE_TESTS = SET / "starter" / "test_cap2_mine.py"
STARTER_MODULE = "starter.bench_station"


def pytest_collection_modifyitems(items):
    for item in items:
        if isinstance(item, pytest.Function) and item.path == LEARNER_TESTS:
            # Resolve the object before changing the name read by ft_report.
            function = item.obj
            item.originalname = f"test_e3_mine_{function.__name__}"


def _nodes(node):
    """Walk one test body without treating nested definitions as executed code."""
    if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef, ast.Lambda)):
        return
    yield node
    for child in ast.iter_child_nodes(node):
        yield from _nodes(child)


def _has_behavioral_assertion(function):
    definition = ast.parse(dedent(inspect.getsource(function))).body[0]
    results = set()
    instances = {}

    def resolve(node):
        if isinstance(node, ast.Name):
            return function.__globals__.get(node.id)
        if isinstance(node, ast.Attribute):
            owner = instances.get(node.value.id) if isinstance(node.value, ast.Name) else None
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
        return any(isinstance(node, ast.Call) and is_starter_callable(node.func) for node in nodes)

    def uses_result(expression):
        return calls_starter(_nodes(expression)) or any(
            isinstance(node, ast.Name) and isinstance(node.ctx, ast.Load) and node.id in results
            for node in _nodes(expression)
        )

    def bind(target, value):
        derived = value is not None and uses_result(value)
        constructor = resolve(value.func) if isinstance(value, ast.Call) else None
        for node in _nodes(target):
            if isinstance(node, ast.Name) and isinstance(node.ctx, ast.Store):
                results.discard(node.id)
                instances.pop(node.id, None)
                if derived:
                    results.add(node.id)
                    if isinstance(constructor, type):
                        instances[node.id] = constructor

    statements = (
        node for statement in definition.body for node in _nodes(statement)
        if isinstance(node, ast.stmt)
    )
    for statement in sorted(statements, key=lambda node: (node.lineno, node.col_offset)):
        if isinstance(statement, ast.Assert) and uses_result(statement.test):
            return True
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
                    if calls_starter(node for body in statement.body for node in _nodes(body)):
                        return True
        if isinstance(statement, ast.Expr) and isinstance(statement.value, ast.Call):
            call = statement.value
            if resolve(call.func) is pytest.raises and len(call.args) >= 2:
                if is_starter_callable(call.args[1]):
                    return True
    return False


@pytest.fixture
def own_test_count(request):
    path = REFERENCE_TESTS if REFERENCE_TESTS.is_file() else LEARNER_TESTS
    functions = {
        inspect.unwrap(item.obj)
        for item in request.session.items
        if isinstance(item, pytest.Function) and item.path == path
    }
    return sum(
        _has_behavioral_assertion(function)
        for function in functions
        if inspect.isfunction(function) and Path(function.__code__.co_filename).resolve() == path
    )
