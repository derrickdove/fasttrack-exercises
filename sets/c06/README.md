# c06 - Use RAII to turn off an instrument

**Time:** about 15 minutes | **Read first:** learncpp 19.3, [Destructors](https://www.learncpp.com/cpp-tutorial/destructors/), 27.3, [Exceptions, functions, and stack unwinding](https://www.learncpp.com/cpp-tutorial/exceptions-functions-and-stack-unwinding/) | **You edit:** `starter/instrument.cpp`.

## What you're building

Keep a simulated instrument's output on during a test step and turn it off when the step ends.

`Instrument` stores a boolean. The supplied `OutputGuard` constructor keeps a reference to the instrument and calls `turnOn()`. Its destructor is called when the guard leaves its block, including when an exception leaves the block. This pattern is called **RAII** (resource acquisition is initialization). It ties cleanup to object lifetime, much like a Python `with` block. Keep the instrument alive longer than the guard. The header already prevents copying a guard.

## How this works

1. On Windows, the runner uses Visual Studio C++ (MSVC) when the C++ tools are installed. Otherwise, have `g++` or `clang++` on PATH. Either compiler works for the runner. Only the optional c08 benchmark command requires `g++` specifically.
2. Edit the file listed above and leave `tests/` alone. From the repo root, run `bash tools/run.sh c06` or, in Windows PowerShell, `powershell -NoProfile -ExecutionPolicy Bypass -File tools\run.ps1 c06`. **Ctrl+Shift+B** also offers **Test: c06**. The runner compiles C++20 and runs the bundled doctest checks.
3. Expect `Exercises: 0 / 3 passed` before editing. Rerun after each exercise and report **all pass / partial / stuck** in the tracker.

## Exercises

### E1 - Enable output

**Goal:** Set the instrument's stored state to on.

**Signature:** `void Instrument::turnOn()`

**Contract:** After the call, `isOn()` returns `true`, even if output was already on.

**Example:** For a default `Instrument instrument;`, `instrument.isOn()` starts false and becomes true after `instrument.turnOn()`.

**If you're stuck:** Look in the header for the field that `isOn()` reads.

### E2 - Disable output

**Goal:** Give the guard a safe way to turn the output off.

**Signature:** `void Instrument::turnOff()`

**Contract:** After the call, `isOn()` returns `false`, even if output was already off.

**Example:** `Instrument instrument(true);` starts on. `instrument.turnOff()` leaves it off.

**If you're stuck:** Think about what should happen if shutdown is requested twice.

### E3 - Clean up on scope exit

**Goal:** Turn output off automatically when the guard is destroyed.

**Signature:** `OutputGuard::~OutputGuard()`

**Contract:** Use the instrument the guard received. Its output must be off after the guard's scope ends normally or because of an exception. This also applies if the output was already on before the guard was created.

**Example:** After `{ OutputGuard guard(instrument); }`, `instrument.isOn()` is false. If the guarded step throws, it is already off when the caller handles the exception.

**If you're stuck:** A name starting with a tilde in the class is its destructor. Which supplied member gives it access to the original instrument? Finish E2 first.

## Say it aloud

- How is a local C++ guard like a Python `with` block?
- What happens to a local guard when an exception leaves its block?
- Why must the instrument outlive a guard that holds a reference to it?
