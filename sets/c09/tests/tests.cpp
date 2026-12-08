#include "doctest.h"
#include "bench_readings.h"

TEST_CASE("E1 count each distinct fault code") {
    const std::unordered_map<std::string, int> expected{
        {"TEMP", 2}, {"temp", 1}, {"LINK", 1}, {"", 2}
    };
    CHECK(countFaultCodes({"TEMP", "", "LINK", "TEMP", "temp", ""}) == expected);
    CHECK(countFaultCodes({}).empty());
}

TEST_CASE("E2 find a duplicate sample ID anywhere in the batch") {
    CHECK(has_duplicate({12, 4, 8, 12}));
    CHECK(has_duplicate({-3, -3}));
    CHECK_FALSE(has_duplicate({0, -3, 3}));
    CHECK_FALSE(has_duplicate({0}));
    CHECK_FALSE(has_duplicate({}));
}

TEST_CASE("E3 take the newest readings in each channel and keep equal pairs") {
    std::vector<BenchReading> readings{
        {2, 4}, {1, 3}, {3, 1}, {1, 8}, {2, 7}, {1, 8}, {2, 5}
    };
    const auto original = readings;
    const std::vector<BenchReading> expected{{1, 8}, {1, 8}, {2, 7}, {2, 5}, {3, 1}};
    const std::vector<BenchReading> all{
        {1, 8}, {1, 8}, {1, 3}, {2, 7}, {2, 5}, {2, 4}, {3, 1}
    };
    CHECK(latestReadingsPerChannel(readings, 2) == expected);
    CHECK(latestReadingsPerChannel(readings, 10) == all);
    CHECK(readings == original);
    CHECK(latestReadingsPerChannel(readings, 0).empty());
    CHECK(latestReadingsPerChannel(readings, -1).empty());
    CHECK(latestReadingsPerChannel({}, 2).empty());
}
