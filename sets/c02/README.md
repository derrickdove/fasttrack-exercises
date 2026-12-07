# c02 - Keep state with static

**Time:** about 15 minutes | **Read first:** learncpp 7.11, [Static local variables](https://www.learncpp.com/cpp-tutorial/static-local-variables/), 7.6, [Internal linkage](https://www.learncpp.com/cpp-tutorial/internal-linkage/), 15.6, [Static member variables](https://www.learncpp.com/cpp-tutorial/static-member-variables/) | **You edit:** `starter/counters.cpp`.

## What you're building

Number successive calls, format a channel label, and count live channel objects.

A local `static` variable keeps its value between calls. At file scope, `static` gives a function or variable name **internal linkage**. That name is local to its **translation unit**, the source file together with what it includes. A `static` class field is storage shared by all objects of that class. Read `include/counters.h` to see the shared field already declared. In E3, each automatic local `Channel` is constructed when its declaration runs and destroyed when its block ends. A local pointer can go out of scope while the dynamically allocated object it points to stays alive. `++` adds one and `--` subtracts one.

## How this works

1. On Windows, the runner uses Visual Studio C++ (MSVC) when the C++ tools are installed. Otherwise, have `g++` or `clang++` on PATH. Either compiler works for the runner. Only the optional c08 benchmark command requires `g++` specifically.
2. Edit the file listed above and leave `tests/` alone. From the repo root, run `bash tools/run.sh c02` or, in Windows PowerShell, `powershell -NoProfile -ExecutionPolicy Bypass -File tools\run.ps1 c02`. **Ctrl+Shift+B** also offers **Test: c02**. The runner compiles C++20 and runs the bundled doctest checks.
3. Expect `Exercises: 0 / 3 passed` before editing. Rerun after each exercise and report **all pass / partial / stuck** in the tracker.

## Exercises

### E1 - Count calls

**Goal:** Keep the count inside the function across calls.

**Signature:** `int nextCallNumber()`

**Contract:** In a fresh process, return 1 on the first call and increase by one on each subsequent call. Use a function-local variable. Calls are sequential and the count fits in an `int`.

**Done when:** Check that the counter is declared `static` inside `nextCallNumber`. The tests check the returned numbers.

**Example:** Three successive calls return `1`, `2`, and `3`.

**If you're stuck:** The initial value is already zero. What makes an everyday local variable start over on each call?

### E2 - Keep the label helper private to the file

**Goal:** Format labels while keeping the helper name local to `counters.cpp`.

**Signatures:** `std::string channelLabel(int channel)` and `static std::string makeLabel(int channel)` (target helper signature).

**Contract:** For a nonnegative channel, return `CH-` followed by its decimal number. Keep `channelLabel` public and give `makeLabel` internal linkage. The tests check the label text. Check the helper's declaration as you review your edit.

**Example:** `channelLabel(12)` returns `"CH-12"`.

**If you're stuck:** The conversion to text already works. Inspect the prefix and the helper's return-type line.

### E3 - Count live channel objects

**Goal:** Track the number of live objects using the supplied static class field.

**Signatures:** `Channel::Channel()`, `Channel::~Channel()`, `int Channel::liveCount()`

**Contract:** The count starts at zero. Creating a channel adds one, and destroying it subtracts one. The supplied query returns the shared count without changing it.

**Example:** With one channel in an outer block and one in a nested block, the count goes `0, 1, 2, 1, 0` as the blocks start and end.

**If you're stuck:** Find the two bodies that run automatically as objects enter and leave their blocks.

## Say it aloud

- What does the `static` keyword do in C and C++ when used in a variable definition? Give an example of a local static call counter.
- What changes when you put `static` on a file-scope helper?
- Why can `Channel::liveCount()` be called before creating a channel?
