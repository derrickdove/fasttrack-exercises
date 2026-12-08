#include "doctest.h"
#include "duplicates.h"

#include <chrono>
#include <numeric>
#include <stdexcept>
#include <utility>

TEST_CASE("E1 flag any repeated reading") {
    CHECK_FALSE(has_duplicate({}));
    CHECK_FALSE(has_duplicate({7}));
    CHECK_FALSE(has_duplicate({12, -2, 7}));
    CHECK(has_duplicate({12, -2, 12}));
    CHECK(has_duplicate({-3, 0, -3}));
    CHECK(has_duplicate({5, 5, 5}));
}

TEST_CASE("E1 scan a large distinct batch within the time budget") {
    using Clock = std::chrono::steady_clock;
    // Catch slow scans on the smaller batch before trying the larger one.
    for (const auto& [size, budgetMs] : {std::pair{60'000, 500.0},
                                        std::pair{600'000, 4400.0}}) {
        std::vector<int> readings(static_cast<std::size_t>(size));
        std::iota(readings.begin(), readings.end(), 0);

        const auto start = Clock::now();
        const bool duplicate = has_duplicate(readings);
        const auto elapsed = Clock::now() - start;
        const double elapsedMs = std::chrono::duration<double, std::milli>(elapsed).count();

        CAPTURE(size);
        CHECK_FALSE(duplicate);
        REQUIRE(elapsedMs < budgetMs);
    }
}

TEST_CASE("E2 report the first code encountered twice") {
    CHECK_FALSE(first_repeat({}).has_value());
    CHECK_FALSE(first_repeat({"E2"}).has_value());
    CHECK(first_repeat({"E2", "e2"}) == std::nullopt);
    CHECK_FALSE(first_repeat({"E2", "E7", "E9"}).has_value());
    CHECK(first_repeat({"E2", "E7", "E9", "E7", "E2"}) == std::string{"E7"});
    CHECK(first_repeat({"E9", "E2", "E9", "E2"}) == std::string{"E9"});
    CHECK(first_repeat({"E9", "E9", "E9"}) == std::string{"E9"});
}

TEST_CASE("E3 include equal readings at most k positions apart") {
    CHECK_FALSE(repeats_within({}, 2));
    CHECK_FALSE(repeats_within({7}, 2));
    CHECK_FALSE(repeats_within({8, 4, 1}, 3));
    CHECK(repeats_within({8, 4, 8}, 2));
    CHECK_FALSE(repeats_within({8, 4, 8}, 1));
    CHECK(repeats_within({-3, -3}, 1));
    CHECK(repeats_within({5, 5, 5}, 1));
    CHECK_FALSE(repeats_within({5, 5, 5}, 0));
    CHECK(repeats_within({4, 1, 2, 4, 4}, 1));
}

TEST_CASE("E3 reject a negative gap limit even for empty input") {
    CHECK_THROWS_AS(repeats_within({}, -1), std::invalid_argument);
    CHECK_THROWS_AS(repeats_within({8, 8}, -1), std::invalid_argument);
}
