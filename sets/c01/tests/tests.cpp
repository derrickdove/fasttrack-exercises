#include "doctest.h"
#include "measurements.h"

TEST_CASE("E1 preserve fractional volts") {
    CHECK(voltsFromMillivolts(1250) == doctest::Approx(1.25));
    CHECK(voltsFromMillivolts(-750) == doctest::Approx(-0.75));
    CHECK(voltsFromMillivolts(0) == 0.0);
}

TEST_CASE("E2 compute a fraction of passing checks") {
    CHECK(passFraction(3, 4) == doctest::Approx(0.75));
    CHECK(passFraction(1, 3) == doctest::Approx(1.0 / 3.0));
    CHECK(passFraction(0, 5) == 0.0);
    CHECK(passFraction(5, 5) == 1.0);
}

TEST_CASE("E3 accept a reading at the minimum") {
    CHECK_FALSE(isPassing(1.99, 2.0));
    CHECK(isPassing(2.0, 2.0));
    CHECK(isPassing(2.01, 2.0));
    CHECK_FALSE_MESSAGE(isPassing(2.0, 2.25), "2.0 V is below a 2.25 V minimum");
    CHECK_MESSAGE(isPassing(-0.5, -0.5), "-0.5 V passes at a -0.5 V minimum");
}
