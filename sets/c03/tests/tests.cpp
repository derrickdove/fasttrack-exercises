#include "doctest.h"
#include "swap_readings.h"

TEST_CASE("E1 swap the values at two addresses") {
    int left = 2;
    int right = -7;
    swapByPointer(&left, &right);
    CHECK(left == -7);
    CHECK(right == 2);
    swapByPointer(&left, &left);
    CHECK(left == -7);
}

TEST_CASE("E2 swap the values through reference parameters") {
    int left = 8;
    int right = 3;
    swapByReference(left, right);
    CHECK(left == 3);
    CHECK(right == 8);
    swapByReference(right, right);
    CHECK(right == 8);
}

TEST_CASE("E3 use a fallback only for a null pointer") {
    const int reading = 7;
    CHECK(readingOr(&reading, -1) == 7);
    CHECK(readingOr(nullptr, -1) == -1);
    CHECK(readingOr(nullptr, 42) == 42);
}
