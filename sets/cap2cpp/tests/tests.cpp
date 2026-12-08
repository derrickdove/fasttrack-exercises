#include "doctest.h"
#include "sample_session.h"

#include <array>
#include <cstdint>
#include <ostream>
#include <stdexcept>
#include <string_view>

struct SampleBufferTestAccess {
    static const std::vector<double>& slots(const SampleBuffer& buffer) {
        return buffer.samples_;
    }
};

namespace {
class FakeSupply : public Supply {
public:
    explicit FakeSupply(std::size_t throwOnRead = 0) : throwOnRead_(throwOnRead) {
    }

    void setOutput(bool enabled) noexcept override {
        record(enabled ? '+' : '-');
    }

    double readSample() override {
        record('r');
        ++reads_;
        if (reads_ == throwOnRead_) {
            throw std::runtime_error("sample failed");
        }
        return static_cast<double>(reads_);
    }

    std::string_view calls() const {
        return {calls_.data(), recorded_};
    }

private:
    void record(char call) noexcept {
        if (recorded_ < calls_.size()) {
            calls_[recorded_++] = call;
        }
    }

    std::array<char, 8> calls_{};
    std::size_t recorded_ = 0;
    std::size_t reads_ = 0;
    std::size_t throwOnRead_;
};
}

TEST_CASE("E1 keep the newest samples and compute their mean") {
    CHECK_THROWS_AS(SampleBuffer(0), std::invalid_argument);
    SampleBuffer buffer(3);
    CHECK(buffer.size() == 0);
    CHECK_THROWS_AS(buffer.latest(), std::logic_error);
    CHECK_THROWS_AS(buffer.mean(), std::logic_error);
    CHECK_THROWS_AS(buffer.at(0), std::out_of_range);

    buffer.push(2.0);
    buffer.push(-1.0);
    CHECK(buffer.size() == 2);
    CHECK(buffer.latest() == -1.0);
    CHECK(buffer.mean() == doctest::Approx(0.5));

    buffer.push(0.25);
    buffer.push(6.0);
    buffer.push(3.5);
    CHECK(buffer.size() == 3);
    CHECK(buffer.at(0) == 0.25);
    CHECK(buffer.at(1) == 6.0);
    CHECK(buffer.latest() == 3.5);
    CHECK(buffer.mean() == doctest::Approx(3.25));
    CHECK_THROWS_AS(buffer.at(3), std::out_of_range);
}

TEST_CASE("E1 overwrite one physical slot without shifting retained samples") {
    for (const std::size_t capacity : {3u, 11u}) {
        CAPTURE(capacity);
        SampleBuffer buffer(capacity);
        for (std::size_t sample = 0; sample < capacity; ++sample) {
            buffer.push(static_cast<double>(sample));
        }
        REQUIRE_MESSAGE(buffer.size() == capacity, "Expected the buffer to be full after filling it");

        for (std::size_t sample = capacity; sample < 3 * capacity; ++sample) {
            CAPTURE(sample);
            const auto& slots = SampleBufferTestAccess::slots(buffer);
            const auto before = slots;
            const auto originalStorage = reinterpret_cast<std::uintptr_t>(slots.data());
            buffer.push(static_cast<double>(sample));
            const auto& after = SampleBufferTestAccess::slots(buffer);
            CHECK_MESSAGE(reinterpret_cast<std::uintptr_t>(after.data()) == originalStorage,
                          "Overwriting should keep the existing vector storage");
            REQUIRE_MESSAGE(after.size() == before.size(), "Overwriting should keep the number of slots");
            std::size_t changed = 0;
            for (std::size_t slot = 0; slot < after.size(); ++slot) {
                changed += before[slot] != after[slot];
            }
            CHECK_MESSAGE(changed == 1, "Expected exactly one physical slot to change");
            REQUIRE(buffer.size() == capacity);
            for (std::size_t index = 0; index < capacity; ++index) {
                CAPTURE(index);
                CHECK(buffer.at(index) == static_cast<double>(sample + 1 - capacity + index));
            }
        }
    }
}

TEST_CASE("E2 report failures by logical index after wrapping") {
    const LimitChecker checker({0.0, 10.0});
    SampleBuffer buffer(4);
    CHECK(checker.check(buffer).pass);
    CHECK(checker.check(buffer).bad_indexes.empty());

    buffer.push(0.0);
    buffer.push(10.0);
    CHECK(checker.check(buffer).pass);
    CHECK(checker.check(buffer).bad_indexes.empty());

    buffer.push(-1.0);
    buffer.push(4.0);
    buffer.push(11.0);
    const Result result = checker.check(buffer);
    const std::vector<std::size_t> expected{1, 3};
    CHECK_FALSE(result.pass);
    CHECK(result.bad_indexes == expected);
}

TEST_CASE("E3 sample while output is on and switch off at scope exit") {
    FakeSupply supply;
    SampleBuffer buffer(2);
    const LimitChecker checker({2.0, 2.0});
    {
        OutputSession session(supply);
        CHECK(supply.calls() == "+");
        const Result result = session.run(3, buffer, checker);
        CHECK_FALSE(result.pass);
        CHECK(result.bad_indexes == std::vector<std::size_t>{1});
        CHECK(supply.calls() == "+rrr");
    }
    CHECK(supply.calls() == "+rrr-");
    CHECK(buffer.size() == 2);
    CHECK(buffer.latest() == 3.0);
}

TEST_CASE("E3 retain and check samples already in the caller's buffer") {
    FakeSupply supply;
    SampleBuffer buffer(3);
    buffer.push(-1.0);
    const LimitChecker checker({0.0, 1.0});
    {
        OutputSession session(supply);
        const Result zero = session.run(0, buffer, checker);
        CHECK_FALSE(zero.pass);
        CHECK(zero.bad_indexes == std::vector<std::size_t>{0});
        CHECK(supply.calls() == "+");
        REQUIRE(buffer.size() == 1);
        CHECK(buffer.at(0) == -1.0);

        const Result positive = session.run(2, buffer, checker);
        CHECK_FALSE(positive.pass);
        const std::vector<std::size_t> expected{0, 2};
        CHECK(positive.bad_indexes == expected);
        CHECK(supply.calls() == "+rr");
        REQUIRE(buffer.size() == 3);
        CHECK(buffer.at(0) == -1.0);
        CHECK(buffer.at(1) == 1.0);
        CHECK(buffer.at(2) == 2.0);
    }
    CHECK(supply.calls() == "+rr-");
}

TEST_CASE("E3 switch output off during unwinding after a failed read") {
    FakeSupply supply(2);
    SampleBuffer buffer(3);
    const LimitChecker checker({0.0, 4.0});
    CHECK_THROWS_WITH_AS(([&] {
        OutputSession session(supply);
        session.run(3, buffer, checker);
    }()), "sample failed", std::runtime_error);
    CHECK(supply.calls() == "+rr-");
    CHECK(buffer.size() == 1);
    CHECK(buffer.latest() == 1.0);
}
