# c04 - Read without changing with const

**Time:** about 15 minutes | **Read first:** learncpp 12.4, [Lvalue references to const](https://www.learncpp.com/cpp-tutorial/lvalue-references-to-const/), 14.4, [Const class objects and const member functions](https://www.learncpp.com/cpp-tutorial/const-class-objects-and-const-member-functions/) | **You edit:** `starter/reading.h`.

## What you're building

Make a reading object's queries safe to call without changing the measurement or the caller's string.

A class groups values and member functions. The supplied constructor stores a voltage and label. Putting `const` after a member function's parameter list lets you call it on a const object. It treats the object as const through `this`, the pointer to the current object. The function can still write to fields marked `mutable`, or change an otherwise writable object through a separate pointer or reference to it (an alias). A `const std::string&` lets a function look at the caller's string without copying it or writing through that reference. The tests check both signatures and behavior.

## How this works

1. On Windows, the runner uses Visual Studio C++ (MSVC) when the C++ tools are installed. Otherwise, have `g++` or `clang++` on PATH. Either compiler works for the runner. Only the optional c08 benchmark command requires `g++` specifically.
2. Edit the file listed above and leave `tests/` alone. From the repo root, run `bash tools/run.sh c04` or, in Windows PowerShell, `powershell -NoProfile -ExecutionPolicy Bypass -File tools\run.ps1 c04`. **Ctrl+Shift+B** also offers **Test: c04**. The runner compiles C++20 and runs the bundled doctest checks.
3. Expect `Exercises: 0 / 3 passed` before editing. Rerun after each exercise and report **all pass / partial / stuck** in the tracker.

## Exercises

### E1 - Read the voltage

**Goal:** Make repeated voltage queries stable.

**Target signature:** `double volts() const`

**Contract:** Return the stored voltage and leave it unchanged. This query must be callable on a const `Reading`.

**Example:** Two calls to `volts()` on a reading constructed with 2.5 return `2.5` both times.

**If you're stuck:** Trace what the first line of the current body does to the stored field, then ask what a const query may do to that field.

### E2 - Compare a label

**Goal:** Accept a borrowed string as read-only.

**Target signature:** `bool hasLabel(const std::string& candidate) const`

**Contract:** Return whether the supplied string exactly matches the stored label. Leave both strings unchanged. The comparison is case-sensitive.

**Example:** For a reading labeled `"CH-1"`, `hasLabel(candidate)` returns `true` when `candidate` holds `"CH-1"`. The variable still holds `"CH-1"` afterward.

**If you're stuck:** Identify which operation changes the caller's string. A comparison can use the string as it arrived.

### E3 - Check a closed range

**Goal:** Query whether the stored voltage is within the limits.

**Target signature:** `bool within(double low, double high) const`

**Contract:** The values are finite and `low <= high`. Return true for voltages at or between the two limits. Leave the reading unchanged and allow the call on a const object.

**Examples:** A 2.5 V reading is within `[2.5, 3.0]` and `[2.5, 2.5]`, and is outside `[0.0, 2.0]`.

**If you're stuck:** Draw both ends of the range and check which comparisons include those endpoints. Check the method's own const qualifier too.

## Say it aloud

- Where does `const` go to make a member function callable on a const object? What can it still change?
- Why might you pass a `std::string` as a const reference?
- Can a const `Reading` call an ordinary non-const member function?
