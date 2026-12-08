# c10 - Copy, move and std::unique_ptr

**Time:** about 40 minutes | **Read first:** c10 Read First in the tracker | **You edit:** `starter/bench_ownership.cpp`.

## What you're building

Copy and move a batch of bench samples, hand off a simulated instrument, and manage the instruments in a test rack.

Assigning a Python list to another variable gives both names the same list. Copying a C++ `std::vector<double>` gives you an independent vector. Moving lets the destination take the vector's storage. A `std::unique_ptr` owns one object and can pass ownership to another `std::unique_ptr` by moving. A `const Instrument&` or a `const Instrument*` lets you read an existing instrument while its owner keeps it alive.

## How this works

1. On Windows, the runner uses Visual Studio C++ (MSVC) when the C++ tools are installed. Otherwise, have `g++` or `clang++` on PATH.
2. Edit the file listed above and leave `tests/` alone. From the repo root, run `bash tools/run.sh c10` or, in Windows PowerShell, `powershell -NoProfile -ExecutionPolicy Bypass -File tools\run.ps1 c10`. **Ctrl+Shift+B** also offers **Test: c10**. The runner compiles C++20 and runs the bundled doctest checks.
3. Expect `Exercises: 0 / 3 passed` before editing. If you see an input name written as `/*name*/`, remove the comment markers before using it. Rerun after each exercise and report **all pass / partial / stuck** in the tracker.

## Exercises

### E1 - Copy and move a sample buffer (easy, 10 minutes)

**Goal:** Copy samples into independent storage or transfer them to a new owner.

**Signatures:** `SampleBuffer(const SampleBuffer& other)`, `SampleBuffer& operator=(const SampleBuffer& other)`, `SampleBuffer(SampleBuffer&& other) noexcept`, and `SampleBuffer& operator=(SampleBuffer&& other) noexcept`.

**Contract:** Copy construction and copy assignment preserve the source and give the destination its own samples. Moving between distinct buffers transfers the samples in order and leaves the source empty and usable. Self-move assignment preserves the buffer. Both assignment operators return `*this`. The constructor from `std::vector<double>` and the `append(double)`, `size() const`, and `at(std::size_t) const` members are supplied. The last member uses zero-based indexing and throws for an invalid index.

**Example:** With `SampleBuffer a({1.5, -2.0}); SampleBuffer b(a); SampleBuffer c(std::move(a));`, both `b` and `c` hold the two samples, and `a.size()` is zero. You can append to `a` again.

**If you're stuck:** Which guarantees does the vector already provide when copied or moved, and which guarantees does `SampleBuffer` add?

<details>
<summary>Later hint</summary>

A defaulted copy operation copies the vector. Move the vector into the destination, then clear the source vector. In move assignment, check for self-assignment before changing either buffer.

</details>

### E2 - Borrow or retire an instrument (easy, 10 minutes)

**Goal:** See how the parameter type tells the caller who owns the instrument.

**Signatures:** `std::unique_ptr<Instrument> makeInstrument(std::string name)`, `std::string instrumentName(const Instrument& instrument)`, and `std::string retireInstrument(std::unique_ptr<Instrument> instrument)`.

**Contract:** Each factory call creates a distinct instrument with the given immutable name and returns its sole owner. The borrow returns the name by value. Retiring takes ownership, returns the name by value, and destroys the instrument by the end of the call expression. A null owner returns an empty string.

**Example:** With `auto scope = makeInstrument("scope");`, `instrumentName(*scope)` returns `"scope"` and `scope` still owns the instrument. `retireInstrument(std::move(scope))` returns `"scope"` and leaves `scope == nullptr`.

**If you're stuck:** `std::make_unique<Instrument>` constructs the object and returns the owner. Let the retirement function's parameter clean up automatically.

### E3 - Manage a rack of instruments (medium, 20 minutes)

**Goal:** Store the owners in the supplied vector and let callers borrow instruments by name.

**Signatures:** `bool Rack::add(std::unique_ptr<Instrument> instrument)`, `bool Rack::remove(const std::string& name)`, and `const Instrument* Rack::find(const std::string& name) const`.

**Contract:** `add` consumes the incoming owner and returns true if the rack stores it. It returns false for null or duplicate names. A rejected duplicate is destroyed by the end of the call expression. Names match exactly, are case-sensitive, and can be empty. `remove` destroys the named instrument and returns true, or returns false for a missing name. `find` returns a borrowed pointer to the stored object or `nullptr` when missing. A lookup pointer remains valid when other items are added or removed, and expires when its instrument is removed or destroyed with the rack.

**Example:** After `rack.add(makeInstrument("scope"))`, `rack.find("scope")` points to the scope. After `rack.remove("scope")`, a fresh lookup returns `nullptr`. Discard the earlier pointer.

**If you're stuck:** Use `get()` on an owner to borrow its address. A vector iterator lets you erase the matching owner. End the search before erasing if the provided name could be a reference to the instrument's own name.

## Say it aloud

- What does a vector copy do, and what does `SampleBuffer` promise you can do after a move?
- What happens to the caller's owner when you pass `*owner` to `instrumentName` or `std::move(owner)` to `retireInstrument`?
- Why can a rack lookup survive vector growth, and when does it become dangling?
