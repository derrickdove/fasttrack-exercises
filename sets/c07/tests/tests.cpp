#include "doctest.h"
#include "checks.h"

static std::vector<int> checkedReadings;

static bool recordAndCheckEven(int reading) {
    checkedReadings.push_back(reading);
    return reading % 2 == 0;
}

static bool isNegative(int reading) {
    return reading < 0;
}

TEST_CASE("E1 use a named check through a function pointer") {
    const Check check = isPositive;
    CHECK(check(4));
    CHECK_FALSE(check(0));
    CHECK_FALSE(check(-3));
}

TEST_CASE("E2 count passes using the supplied check") {
    const std::vector<int> readings{-2, -1, 0, 2, 3, -2};
    checkedReadings.clear();
    CHECK(countPasses(readings, recordAndCheckEven) == 4);
    CHECK(checkedReadings == readings);
    CHECK(countPasses(readings, isNegative) == 3);
    checkedReadings.clear();
    CHECK(countPasses({}, recordAndCheckEven) == 0);
    CHECK(checkedReadings.empty());
}

TEST_CASE("E3 count readings near zero with an inline check") {
    CHECK(countNearZero({-3, -2, 0, 2, 3, 2}) == 4);
    CHECK_MESSAGE(countNearZero({-1}) == 1, "The single reading -1 should count as one pass");
    CHECK_MESSAGE(countNearZero({1}) == 1, "The single reading 1 should count as one pass");
    CHECK(countNearZero({-4, 8}) == 0);
    CHECK(countNearZero({}) == 0);
}
