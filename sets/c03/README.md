# c03 - Pointers and references

**Time:** about 15 minutes | **Read first:** learncpp 12.3, [Lvalue references](https://www.learncpp.com/cpp-tutorial/lvalue-references/), 12.7, [Introduction to pointers](https://www.learncpp.com/cpp-tutorial/introduction-to-pointers/), 12.8, [Null pointers](https://www.learncpp.com/cpp-tutorial/null-pointers/) | **You edit:** `starter/swap_readings.cpp`.

## What you're building

Swap two readings in place, then read from an optional sensor value.

A **pointer** holds an address. At a call site, `&reading` takes the address of `reading`. Inside a function, `*pointer` reads or writes the object at that address. A **reference** is another name for an existing object. A parameter declared `int&` lets the caller pass a variable directly and lets the function update that same variable. `nullptr` is the pointer value for no object. `const int*` lets you read the object through the pointer.

## How this works

1. On Windows, the runner uses Visual Studio C++ (MSVC) when the C++ tools are installed. Otherwise, have `g++` or `clang++` on PATH. Either compiler works for the runner. Only the optional c08 benchmark command requires `g++` specifically.
2. Edit the file listed above and leave `tests/` alone. From the repo root, run `bash tools/run.sh c03` or, in Windows PowerShell, `powershell -NoProfile -ExecutionPolicy Bypass -File tools\run.ps1 c03`. **Ctrl+Shift+B** also offers **Test: c03**. The runner compiles C++20 and runs the bundled doctest checks.
3. Expect `Exercises: 0 / 3 passed` before editing. If you see an input name written as `/*name*/`, remove the comment markers before using it. Rerun after each exercise and report **all pass / partial / stuck** in the tracker.

## Exercises

### E1 - Swap by pointer

**Goal:** Change both caller variables using addresses.

**Signature:** `void swapByPointer(int* left, int* right)`

**Contract:** Both pointers refer to live integers. Exchange the stored values, including when both point to the same integer. `void` means there is no return value.

**Example:** If `a` is 2 and `b` is -7, `swapByPointer(&a, &b)` leaves `a` at -7 and `b` at 2.

**If you're stuck:** The parameters hold addresses. Save one pointed-to value before replacing it.

### E2 - Swap by reference

**Goal:** Exchange the same kind of values through aliases.

**Signature:** `void swapByReference(int& left, int& right)`

**Contract:** Exchange the caller's integers, including when both arguments name the same integer.

**Example:** If `a` is 8 and `b` is 3, `swapByReference(a, b)` leaves `a` at 3 and `b` at 8.

**If you're stuck:** Compare the call to E1. How do you refer to the caller's value now that the parameter itself is an alias?

### E3 - Read an optional value safely

**Goal:** Handle a missing reading before accessing the pointer.

**Signature:** `int readingOr(const int* reading, int fallback)`

**Contract:** Return the pointed-to value if the pointer names a live integer, or `fallback` if it is `nullptr`. Leave the input unchanged.

**Examples:** `readingOr(nullptr, -1)` returns `-1`. With `value = 7`, `readingOr(&value, -1)` returns `7`.

**If you're stuck:** The currently supplied result is correct in one case. Decide which condition selects that case before using `*`.

## Say it aloud

- How does a pointer parameter differ from a reference parameter at the call site?
- When would you use a pointer to represent an optional reading?
- What is the danger of dereferencing `nullptr`?
