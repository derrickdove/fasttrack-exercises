#include "doctest.h"
#include "duplicates.h"

#include <stdexcept>

TEST_CASE("E1 flag any repeated reading") {
    CHECK_FALSE(has_duplicate({}));
    CHECK_FALSE(has_duplicate({7}));
    CHECK_FALSE(has_duplicate({12, -2, 7}));
    CHECK(has_duplicate({12, -2, 12}));
    CHECK(has_duplicate({-3, 0, -3}));
    CHECK(has_duplicate({5, 5, 5}));
}

TEST_CASE("E1 use a hash scan on an unsorted batch") {
    const auto checkHashScan = [](const std::vector<Reading>& readings, bool expected) {
        Reading::operations = {};
        const bool duplicate = has_duplicate(readings);
        const auto operations = Reading::operations;
        CHECK_MESSAGE(duplicate == expected, "Expected duplicate status for this unsorted batch");
        CHECK_MESSAGE(operations.orderings == 0, "A hash scan should not sort or order the readings");
        CHECK_MESSAGE(operations.hashes > 0, "Expected the scan to hash the readings");
        // Allow different standard libraries to rehash or check buckets differently.
        CHECK_MESSAGE(operations.hashes + operations.equalities <= 16 * readings.size(),
                      "Expected hash and equality work to stay within 16 operations per reading");
    };

    for (const int size : {256, 4096}) {
        std::vector<Reading> readings;
        readings.reserve(size + 1);
        for (int index = 0; index < size; ++index) {
            // An odd multiplier permutes all residues modulo a power of two.
            readings.emplace_back((index * 109 + 31) % size - size / 2);
        }

        CAPTURE(size);
        checkHashScan(readings, false);
        readings.push_back(readings[size / 3]);
        checkHashScan(readings, true);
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
