# c05 - Return data that outlives a function

**Time:** about 15 minutes | **Read first:** learncpp 20.2, [The stack and the heap](https://www.learncpp.com/cpp-tutorial/the-stack-and-the-heap/), 16.5, [Returning std::vector](https://www.learncpp.com/cpp-tutorial/returning-stdvector-and-an-introduction-to-move-semantics/), 22.5, [std::unique_ptr](https://www.learncpp.com/cpp-tutorial/stdunique_ptr/) | **You edit:** `starter/samples.cpp`.

## What you're building

Return station samples in three forms the caller can safely keep using.

A function's ordinary local variables typically live on the **stack** and are destroyed when the function returns. An address of one of those locals is then a **dangling pointer**. Dynamic storage, often called the **heap**, can last beyond a function call. A vector owns its elements, and a `std::unique_ptr` owns one dynamically allocated object and frees it automatically. In Python, returning a list lets callers keep using it. In C++, returning a vector by value gives the caller a vector that owns its elements.

## How this works

1. On Windows, the runner uses Visual Studio C++ (MSVC) when the C++ tools are installed. Otherwise, have `g++` or `clang++` on PATH. Either compiler works for the runner. Only the optional c08 benchmark command requires `g++` specifically.
2. Edit the file listed above and leave `tests/` alone. From the repo root, run `bash tools/run.sh c05` or, in Windows PowerShell, `powershell -NoProfile -ExecutionPolicy Bypass -File tools\run.ps1 c05`. **Ctrl+Shift+B** also offers **Test: c05**. The runner compiles C++20 and runs the bundled doctest checks.
3. Expect `Exercises: 0 / 3 passed` before editing. If you see an input name written as `/*name*/`, remove the comment markers before using it. Rerun after each exercise and report **all pass / partial / stuck** in the tracker.

## Exercises

### E1 - Replace the escaped local address with a value

**Goal:** Let the caller keep a single sample safely.

**Signature:** `int captureSample(int measured)`

**Contract:** Return the measured number by value. The old routine returned `&sample` when `sample` was local. The broken return is shown only in a comment and the supplied signature now returns an `int`. Complete the body and explain why the old return leaves the caller with a dangling pointer.

**Example:** `captureSample(17)` returns `17`. A later call with `-3` leaves the caller's saved `17` intact.

**If you're stuck:** Trace the local sample from the return statement to the next line in the caller.

### E2 - Return a batch by value

**Goal:** Return two samples in a container that owns them.

**Signature:** `std::vector<int> makeSamples(int first, int second)`

**Contract:** Return a new vector with exactly the two supplied values in order, including duplicates.

**Example:** `makeSamples(5, -7)` returns a vector containing `5` and `-7`.

**If you're stuck:** Compare the number of elements in the starter result with the number the caller expects.

### E3 - Return an owning pointer

**Goal:** Give the caller sole ownership of a dynamically allocated sample.

**Signature:** `std::unique_ptr<int> makeOwnedSample(int measured)`

**Contract:** Return a non-null, owning pointer to a new `int` initialized to `measured`. Each call creates a separate object.

**Example:** `auto sample = makeOwnedSample(11);` lets the caller read `11` with `*sample`.

**Worked example:** `auto voltage = std::make_unique<double>(1.5);` creates an owned `double`. The type goes in `<double>`, the initial value goes in `(1.5)`, and `*voltage` reads the value.

## Say it aloud

- What happens to a local variable when its function returns? What happens to any pointer to it?
- What keeps a returned vector's elements alive?
- Who frees the object owned by a `std::unique_ptr`?
