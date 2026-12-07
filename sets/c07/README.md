# c07 - Pass checks as function pointers and lambdas

**Time:** about 15 minutes | **Read first:** learncpp 20.1, [Function pointers](https://www.learncpp.com/cpp-tutorial/function-pointers/), 20.6, [Introduction to lambdas](https://www.learncpp.com/cpp-tutorial/introduction-to-lambdas-anonymous-functions/) | **You edit:** `starter/checks.cpp`.

## What you're building

Let the same test runner count passes using different rules.

A **function pointer** holds the address of a function. The alias `Check` in `include/checks.h` means a pointer to a function taking one `int` and returning `bool`. Pass a function by name and invoke the pointer with `check(reading)`. A **lambda** is a function you define where you use it. A lambda with an empty capture list `[]` can be passed as a `Check` when its input and output types match. A lambda that captures a variable does not convert to `Check`. In Python you can pass any callable object, including a function, a lambda that uses an enclosing variable, or an object with `__call__`.

For example, `Check isZero = [](int value) { return value == 0; };` uses `[]` for no captures, `(int value)` for the input, and a body that returns a boolean. Calling `isZero(0)` returns `true`.

## How this works

1. On Windows, the runner uses Visual Studio C++ (MSVC) when the C++ tools are installed. Otherwise, have `g++` or `clang++` on PATH. Either compiler works for the runner. Only the optional c08 benchmark command requires `g++` specifically.
2. Edit the file listed above and leave `tests/` alone. From the repo root, run `bash tools/run.sh c07` or, in Windows PowerShell, `powershell -NoProfile -ExecutionPolicy Bypass -File tools\run.ps1 c07`. **Ctrl+Shift+B** also offers **Test: c07**. The runner compiles C++20 and runs the bundled doctest checks.
3. Expect `Exercises: 0 / 3 passed` before editing. If you see an input name written as `/*name*/`, remove the comment markers before using it. Rerun after each exercise and report **all pass / partial / stuck** in the tracker.

## Exercises

### E1 - Write a named check

**Goal:** Supply a function the test runner can call through a pointer.

**Signature:** `bool isPositive(int reading)`

**Contract:** Return true for a reading greater than zero.

**Example:** With `Check check = isPositive;`, `check(4)` is true and `check(0)` is false.

**If you're stuck:** A comparison already produces a boolean result.

### E2 - Count passes using a supplied check

**Goal:** Reuse the loop with different check functions.

**Signature:** `int countPasses(const std::vector<int>& readings, Check check)`

**Contract:** The caller supplies a valid function pointer. Call it once per reading, in order, and return the number of true results. The count fits in an `int`. An empty vector returns zero.

**Example:** For `{-2, -1, 0, 2, 3}`, an even-number check gives three passes.

**If you're stuck:** `for (int reading : readings)` visits each value. Use the function parameter to decide whether to add a pass.

### E3 - Pass an inline lambda

**Goal:** Reuse E2 with a small, unnamed check.

**Signature:** `int countNearZero(const std::vector<int>& readings)`

**Contract:** Call `countPasses` with a captureless lambda that accepts readings between -2 and 2 inclusive.

**Done when:** Show your coach the captureless lambda at the `countPasses` call site.

**Example:** `countNearZero({-3, -2, 0, 2, 3, 2})` returns `4`.

**If you're stuck:** Start with the shape `[](int value) { ... }`. Which comparison decides what to return? Finish E2 first.

## Say it aloud

- Which lambdas can you pass as a `Check`? What kinds of callable objects can Python pass to a test runner?
- What does a lambda let you define where you use it?
- Why can E2 count both positive readings and even readings without changing its loop?
