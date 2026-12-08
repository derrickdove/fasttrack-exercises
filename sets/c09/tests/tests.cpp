#include "doctest.h"
#include "bench_readings.h"

TEST_CASE("E1 count each distinct fault code") {
    const auto checkCounts = [](const ReadingBatch<std::string>& codes,
                                const std::unordered_map<std::string, int>& expected) {
        const auto counts = countFaultCodes(codes);
        CHECK_MESSAGE(codes.reads() == codes.size(), "Expected to read each input code exactly once");
        REQUIRE_MESSAGE(counts.size() == expected.size(), "Expected one entry for each distinct code");
        for (const auto& [code, count] : expected) {
            CAPTURE(code);
            const auto found = counts.find(code);
            REQUIRE_MESSAGE(found != counts.end(), "Expected a count for this fault code");
            CHECK(found->second == count);
        }
    };

    checkCounts({"TEMP", "", "LINK", "TEMP", "temp", ""},
                {{"TEMP", 2}, {"temp", 1}, {"LINK", 1}, {"", 2}});
    checkCounts({"BIAS", "BIAS", "OFFSET", "BIAS", "OFFSET"},
                {{"BIAS", 3}, {"OFFSET", 2}});
    CHECK(countFaultCodes({}).empty());
}

TEST_CASE("E2 find a duplicate sample ID anywhere in the batch") {
    CHECK(has_duplicate({12, 4, 8, 12}));
    CHECK(has_duplicate({-3, -3}));
    const ReadingBatch<int> early{17, -4, 17, 88, 23, -5, 42};
    CHECK_MESSAGE(has_duplicate(early), "Expected the second 17 to be reported as a duplicate");
    CHECK_MESSAGE(early.readExtent() == 3, "Expected to read through the second 17 and stop there");

    const ReadingBatch<int> distinct{0, -3, 3};
    CHECK_FALSE(has_duplicate(distinct));
    CHECK_MESSAGE(distinct.readExtent() == distinct.size(), "Expected to scan through the last ID when there is no repeat");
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
