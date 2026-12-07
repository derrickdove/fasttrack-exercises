#include "doctest.h"
#include "samples.h"

TEST_CASE("E1 return a sample value that survives the function call") {
    const int first = captureSample(17);
    const int second = captureSample(-3);
    CHECK(first == 17);
    CHECK(second == -3);
}

TEST_CASE("E2 return a vector that owns both samples in order") {
    const auto first = makeSamples(5, -7);
    const auto second = makeSamples(2, 2);
    const std::vector<int> expectedFirst{5, -7};
    const std::vector<int> expectedSecond{2, 2};
    CHECK(first == expectedFirst);
    CHECK(second == expectedSecond);
}

TEST_CASE("E3 return an independently owned sample for each call") {
    auto first = makeOwnedSample(11);
    auto second = makeOwnedSample(-3);
    REQUIRE(first != nullptr);
    REQUIRE(second != nullptr);
    CHECK(*first == 11);
    CHECK(*second == -3);
    *first = 20;
    CHECK(*second == -3);
}
