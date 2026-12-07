# c08 - Compare a C++ and Python numeric loop

**Time:** about 15 minutes | **Read first:** learncpp 16.8, [Range-based for loops](https://www.learncpp.com/cpp-tutorial/range-based-for-loops-for-each/), 18.4, [Timing your code](https://www.learncpp.com/cpp-tutorial/timing-your-code/) | **You edit:** `starter/power.cpp`.

## What you're building

Calculate the sum of squares and mean square of station readings. The optional benchmark times the same sum in C++ and Python.

Python's integers can grow as needed. In C++, choose a type wide enough for the multiplication and the running total. If two `int` values are multiplied first, storing their product in a wider type afterward is too late. The tests check numeric results.

## How this works

1. On Windows, the runner uses Visual Studio C++ (MSVC) when the C++ tools are installed. Otherwise, have `g++` or `clang++` on PATH. Either compiler works for the runner. Only the optional c08 benchmark command requires `g++` specifically.
2. Edit the file listed above and leave `tests/` alone. From the repo root, run `bash tools/run.sh c08` or, in Windows PowerShell, `powershell -NoProfile -ExecutionPolicy Bypass -File tools\run.ps1 c08`. **Ctrl+Shift+B** also offers **Test: c08**. The runner compiles C++20 and runs the bundled doctest checks.
3. Expect `Exercises: 0 / 3 passed` before editing. If you see an input name written as `/*name*/`, remove the comment markers before using it. Rerun after each exercise and report **all pass / partial / stuck** in the tracker.

## Exercises

### E1 - Square one sample

**Goal:** Keep a product bigger than a 32-bit `int` can hold.

**Signature:** `long long square(int sample)`

**Contract:** Return the mathematical square. Inputs are between -50,000 and 50,000, inclusive.

**Examples:** `square(-3)` returns `9`. `square(50000)` returns `2500000000`.

**If you're stuck:** Check the types of the two operands at the moment you multiply.

### E2 - Add the squares

**Goal:** Compute the total over all samples.

**Signature:** `long long sumSquares(const std::vector<int>& samples)`

**Contract:** Reuse `square` on each input and add the results. Inputs obey E1's range, the full sum fits in `long long`, and the empty sum is zero.

**Example:** `sumSquares({-2, 0, 2, 3})` returns `17`.

**If you're stuck:** Start with a zero total. Which type must hold that total even if the vector includes several large readings?

### E3 - Compute the mean square

**Goal:** Average the squared values and preserve fractions.

**Signature:** `double meanSquare(const std::vector<int>& samples)`

**Contract:** Use the E2 total divided by the number of samples. Return `0.0` for an empty vector.

**Examples:** `meanSquare({-1, 2})` returns `2.5`. `meanSquare({})` returns `0.0`.

**If you're stuck:** Check for no samples before dividing. Use `static_cast<double>(...)` to convert each operand for floating-point division.

**Done when:** Show your coach where E2 calls `square` and where E3 uses the total from `sumSquares`.

## Optional benchmark

Both programs build the same 500,000 samples before timing one sum and print the result followed by elapsed seconds. Run each a few times on the same machine and use the middle time for each language. Divide Python seconds by C++ seconds to get the ratio for this loop on that machine.

Save this as a scratch `benchmark.py` and run `python benchmark.py` (or `python3 benchmark.py`).

```python
from time import perf_counter

samples = [i % 100 for i in range(500_000)]
start = perf_counter()
total = 0
for sample in samples:
    total += sample * sample
seconds = perf_counter() - start
print(total, seconds)
```

Save this as a scratch `benchmark.cpp` in the repo root, outside `starter/`.

```cpp
#include "power.h"
#include <chrono>
#include <iostream>

int main() {
    std::vector<int> samples;
    samples.reserve(500000);
    for (int i = 0; i < 500000; ++i) {
        samples.push_back(i % 100);
    }

    using Clock = std::chrono::steady_clock;
    const auto start = Clock::now();
    const auto total = sumSquares(samples);
    const std::chrono::duration<double> elapsed = Clock::now() - start;
    std::cout << total << ' ' << elapsed.count() << '\n';
}
```

For this optional Windows benchmark, use `g++` (for example, MinGW-w64) on PATH. Build from the repo root. Run `./benchmark.exe` in Bash or `.\benchmark.exe` in PowerShell.

```text
g++ -std=c++20 -O2 -static -I sets/c08/include sets/c08/starter/power.cpp benchmark.cpp -o benchmark.exe
```

Fill in this notes block after confirming the two totals match.

```text
Python seconds:
C++ seconds:
Python seconds / C++ seconds:
```

## Say it aloud

- Consider C/C++ for firmware, native interfaces or driver SDKs, hard real-time deadlines, or a compute bottleneck you have measured. Use Python for instrument orchestration (sending commands and collecting readings), test sequencing, and reporting. Which would you choose for a station that spends most of its time waiting for instruments?
- If you ran the optional benchmark, why did it create the input before starting the timer?
