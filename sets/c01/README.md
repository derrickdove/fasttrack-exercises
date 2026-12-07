# c01 - Compile and run your first C++ functions

**Time:** about 15 minutes | **Read first:** learncpp 0.7, [Compiling your first program](https://www.learncpp.com/cpp-tutorial/compiling-your-first-program/), 2.1, [Introduction to functions](https://www.learncpp.com/cpp-tutorial/introduction-to-functions/), 4.1, [Fundamental data types](https://www.learncpp.com/cpp-tutorial/introduction-to-fundamental-data-types/), 6.2, [Arithmetic operators](https://www.learncpp.com/cpp-tutorial/arithmetic-operators/) | **You edit:** `starter/measurements.cpp`.

## What you're building

Convert a voltage, calculate a pass fraction, and check a voltage threshold for a test station.

In Python, `def` starts a function and type hints are optional. Here the return type comes before the function name, each parameter has a type, and braces surround the function body. `int` stores whole numbers, `double` stores numbers with fractional parts, and `bool` is `true` or `false`. A compiler turns the source files into a program. `include/measurements.h` declares what the tests can call, and the `.cpp` file defines what the functions do. Doctest supplies the test program's entry point.

## How this works

1. On Windows, the runner uses Visual Studio C++ (MSVC) when the C++ tools are installed. Otherwise, have `g++` or `clang++` on PATH. Either compiler works for the runner. Only the optional c08 benchmark command requires `g++` specifically.
2. Edit the file listed above and leave `tests/` alone. From the repo root, run `bash tools/run.sh c01` or, in Windows PowerShell, `powershell -NoProfile -ExecutionPolicy Bypass -File tools\run.ps1 c01`. **Ctrl+Shift+B** also offers **Test: c01**. The runner compiles C++20 and runs the bundled doctest checks.
3. Expect `Exercises: 0 / 3 passed` before editing. Rerun after each exercise and report **all pass / partial / stuck** in the tracker.

## Exercises

### E1 - Convert millivolts to volts

**Goal:** Preserve fractional volts.

**Signatures:** `double voltsFromMillivolts(int millivolts)` (public) and `static int scaledVolts(int millivolts)` (starter helper whose return type you should fix).

**Contract:** Divide the input by 1,000 and retain its sign and fractional part. Keep the public signature.

**Done when:** Show your coach where `voltsFromMillivolts` calls `scaledVolts` and uses its returned value.

**Examples:** `voltsFromMillivolts(1250)` returns `1.25`. `voltsFromMillivolts(-750)` returns `-0.75`.

**If you're stuck:** Follow the value through the division and then across the helper's return. Which of those steps currently uses only whole numbers?

### E2 - Calculate the pass fraction

**Goal:** Return the share of checks that passed.

**Signature:** `double passFraction(int passed, int total)`

**Contract:** `total` is positive and `passed` is between zero and `total`, inclusive. Return the fraction from 0.0 through 1.0.

**Example:** `passFraction(3, 4)` returns `0.75`.

**If you're stuck:** Unlike Python's `/`, C++ division of two integers drops the fractional part. Check when the change to a floating-point type needs to happen. `static_cast<double>(value)` converts an expression to `double`.

### E3 - Check the minimum voltage

**Goal:** Return the pass/fail decision as a boolean.

**Signature:** `bool isPassing(double reading, double minimum)`

**Contract:** The inputs are finite. A reading passes when it reaches or exceeds the minimum.

**Examples:** `isPassing(2.0, 2.0)` is `true`. `isPassing(1.99, 2.0)` is `false`.

**If you're stuck:** Try tracing the current comparison when both arguments are equal.

## Say it aloud

- What does the compiler do before you can run a C++ program?
- What is the difference between `3 / 4` and `3.0 / 4` in C++?
- Where do you find a function's return type in its declaration?
