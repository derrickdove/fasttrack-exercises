# cap2cpp - Sample and check a supply with RAII

**Day:** 58 | **Time:** 60 minutes | **Read first:** Capstone 2 in the tracker | **You edit:** `starter/sample_session.cpp` and your new `tests/tests_mine.cpp`.

## What you're building

Keep the most recent station readings in an owning ring buffer, check them against limits, and switch a simulated supply off when a sampling session leaves scope. The vector releases its storage automatically, and the session destructor handles output cleanup much like a Python `with` block.

## How this works

1. On Windows, the runner uses Visual Studio C++ (MSVC) when the C++ tools are installed. Otherwise, have `g++` or `clang++` on PATH.
2. From the repo root, run `bash tools/run.sh cap2cpp` or `powershell -NoProfile -ExecutionPolicy Bypass -File tools\run.ps1 cap2cpp`. **Ctrl+Shift+B** also offers **Test: cap2cpp**. The runner builds C++20 and runs doctest.
3. Expect `Exercises: 0 / 3 passed` before editing. Keep the public signatures in `include/sample_session.h` and leave the bundled `tests/tests.cpp` as supplied. If a parameter is written as `/*name*/`, remove the comment markers before using it. Rerun after each milestone and report **all pass / partial / stuck** in the tracker.

## Exercises

### E1 - Keep the latest readings in a ring (15 minutes)

**Signatures:** `explicit SampleBuffer(std::size_t capacity)`, `void push(double sample)`, `std::size_t size() const`, `double latest() const`, `double at(std::size_t index) const`, `double mean() const`.

**Contract:** Capacity must be positive. Zero throws `std::invalid_argument`. Once full, each push replaces the oldest sample in its existing vector slot. Leave the other slots in place. Report the retained count, newest value, and mean of retained values. For the mean, assume finite samples and a sum that fits in a `double`. Both `latest()` and `mean()` throw `std::logic_error` when empty. `at(0)` reads the oldest retained sample, and any index at or beyond `size()` throws `std::out_of_range`.

**Milestone:** With capacity 2, pushing 1, 3, and 8 leaves 3 and 8, with mean 5.5. Keep a write position you can wrap back to zero.

### E2 - Check limits (10 minutes)

**Signatures:** `explicit LimitChecker(Limits limits)`, `Result check(const SampleBuffer& buffer) const`. `Limits` holds `double minimum` and `double maximum`. `Result` holds `bool pass` and `std::vector<std::size_t> bad_indexes`.

**Contract:** The bounds are finite and ordered. Both endpoints pass. Report the zero-based indexes of all failures in oldest-to-newest order using E1's `at()`. Pass when the list is empty, including for an empty buffer.

**Milestone:** For retained readings `{3, 8}` and limits `{3, 7}`, return `{false, {1}}`.

### E3 - Guard the output and run a batch (medium, 25 minutes)

**Signatures:** `explicit OutputSession(Supply& supply) noexcept`, `~OutputSession() noexcept`, `Result run(std::size_t count, SampleBuffer& buffer, const LimitChecker& checker)`. The supplied interface has `virtual ~Supply() = default`, `virtual void setOutput(bool enabled) noexcept = 0` and `virtual double readSample() = 0`.

**Contract:** The supply outlives the noncopyable, nonmovable session. Construction sets output on and destruction sets it off. Each run reads exactly `count` samples into the caller's buffer and then checks everything it retains, including any earlier samples still present. A read exception propagates and earlier successful pushes stay in the buffer.

**Milestone:** The fake supply records on, read, and off calls. Make it pass both the normal run and the run that throws on its second read and unwinds past the session.

## Write your own tests (10 minutes)

Write at least 3 of your own doctest cases in `tests/tests_mine.cpp`. Include `doctest.h` and `sample_session.h`, and start each unique case name with `E1 `, `E2 `, or `E3 ` to add it to that exercise. Self-check the count. The runner scores exercise groups. Ideas include a capacity of one, equal limits, and a zero-sample run on a prefilled buffer.

## Say it aloud

- How does replacing a single slot let a ring buffer overwrite its oldest sample in constant time?
- Where does the supply get turned off when a read throws?
