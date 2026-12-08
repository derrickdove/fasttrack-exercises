# c11 - Inheritance and virtual functions for instrument drivers

**Time:** about 40 minutes | **Read first:** c11 Read First in the tracker | **You edit:** `starter/instrument_drivers.cpp`.

## What you're building

Give a fake digital multimeter (DMM) and a fake power supply a shared interface. Read a batch of instruments through that interface, then give a station an instrument it can use in a test without hardware.

A pure virtual method ends in `= 0`. It makes `Instrument` abstract, so callers create concrete drivers and use them through a base pointer or reference. As with Python method calls, the object's actual type determines which implementation runs. In C++, `override` asks the compiler to check that a derived method matches a virtual method in the base.

## How this works

1. On Windows, the runner uses Visual Studio C++ (MSVC) when the C++ tools are installed. Otherwise, have `g++` or `clang++` on PATH.
2. Edit the file listed above and leave `tests/` alone. From the repo root, run `bash tools/run.sh c11` or, in Windows PowerShell, `powershell -NoProfile -ExecutionPolicy Bypass -File tools\run.ps1 c11`. **Ctrl+Shift+B** also offers **Test: c11**. The runner compiles C++20 and runs the bundled doctest checks.
3. Expect `Exercises: 0 / 3 passed` before editing. If you see an input name written as `/*name*/`, remove the comment markers before using it. Rerun after each exercise and report **all pass / partial / stuck** in the tracker.

## Exercises

### E1 - Implement two drivers (easy, 10 minutes)

**Goal:** Implement two concrete drivers with the same base interface.

**Supplied interface:** `virtual std::string id() const = 0;`, `virtual double read() = 0;`, and `virtual ~Instrument() = default;`.

**Signatures:** `FakeDmm(std::string id, std::vector<double> readings)`, `FakeSupply(std::string id, double voltage)`, and on each class `std::string id() const override` and `double read() override`. The constructors and override declarations are supplied.

**Contract:** Both drivers return their stored ID. Each DMM read consumes the next scripted value in order. Once the script is exhausted, including an empty script, every read throws `std::out_of_range`. The supply returns its configured voltage on every read.

**Example:** `FakeDmm("DMM-1", {1.25, -0.5})` returns 1.25, then -0.5, then throws. `FakeSupply("PSU-1", 5.0)` always reads 5.0.

**If you're stuck:** The DMM already has a next-reading index. Try `vector::at()` for bounds-checked access. Advance the index only after a successful read.

### E2 - Read a batch through the base interface (easy, 10 minutes)

**Goal:** Collect readings from any concrete driver by calling the same virtual method.

**Signature:** `std::vector<double> readAll(std::vector<std::unique_ptr<Instrument>>& instruments)`

**Contract:** Every entry owns a live instrument. Call `read()` once per entry in vector order and return the values in that order. Preserve the input vector and its ownership. Empty input returns an empty vector. If a read throws, let the exception propagate.

**Example:** For a DMM with script `{1.25, -0.5}` and a supply set to 5.0, two calls on the same batch return `{1.25, 5.0}` and then `{-0.5, 5.0}`.

**If you're stuck:** A range-for can bind each pointer by reference. Use `->` to call a member through a `unique_ptr`.

### E3 - Inject a driver into a station (medium, 20 minutes)

**Goal:** Use the same limit-checking code with any driver, including a fake that counts calls.

**Signatures:** `explicit Station(Instrument& instrument)` and `bool Station::withinLimits(double low, double high)`. The constructor is supplied.

**Contract:** The station borrows its instrument, which must outlive it. Construction takes no reading. For finite limits with `low <= high`, each check reads once and returns true when the value is at or between the limits. Let read exceptions propagate.

**Example:** A reading of 5.0 passes `withinLimits(4.5, 5.0)` and fails `withinLimits(5.1, 6.0)`. Each check adds one to the fake's call count.

**If you're stuck:** Initialize the reference in the constructor's initializer list, as shown in the starter. In the check, store the reading in a local variable so both comparisons use the same sample.

**Why the virtual destructor matters:** A `std::unique_ptr<Instrument>` with its default deleter deletes through an `Instrument*`. The virtual destructor makes that deletion run the concrete driver's destructor and then the base destructor. Deleting a derived object through this base pointer without a virtual destructor would be undefined behavior. The test resets a base pointer and checks the derived fake's static destruction counter.

## Say it aloud

- How does a call to `read()` through `Instrument&` reach the concrete driver?
- Who owns the instruments in E2, and who keeps the station's instrument alive in E3?
- Why does the destructor need to be virtual when an owning pointer uses the base type?
