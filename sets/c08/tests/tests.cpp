#include "doctest.h"
#include "power.h"

TEST_CASE("E1 widen the integer before squaring") {
    CHECK(square(-3) == 9);
    CHECK(square(0) == 0);
    CHECK(square(50000) == 2500000000LL);
    CHECK_MESSAGE(square(-50000) == 2500000000LL, "Squaring -50000 should return 2500000000");
    CHECK_MESSAGE(square(-46341) == 2147488281LL, "Squaring -46341 should return 2147488281");
}

TEST_CASE("E2 add every squared sample in a wide accumulator") {
    CHECK(sumSquares({-2, 0, 2, 3}) == 17);
    CHECK(sumSquares({50000, 50000}) == 5000000000LL);
    CHECK(sumSquares({}) == 0);
}

TEST_CASE("E3 keep the fractional part of the mean square") {
    CHECK(meanSquare({-1, 2}) == doctest::Approx(2.5));
    CHECK(meanSquare({3}) == doctest::Approx(9.0));
    CHECK(meanSquare({}) == 0.0);
}
