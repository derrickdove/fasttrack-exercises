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

    left = 0;
    right = 19;
    swapByPointer(&left, &right);
    CHECK_MESSAGE(left == 19, "Swapping (0, 19) by pointer should leave 19 on the left");
    CHECK_MESSAGE(right == 0, "Swapping (0, 19) by pointer should leave 0 on the right");
}

TEST_CASE("E2 swap the values through reference parameters") {
    int left = 8;
    int right = 3;
    swapByReference(left, right);
    CHECK(left == 3);
    CHECK(right == 8);
    swapByReference(right, right);
    CHECK(right == 8);

    left = -12;
    right = 0;
    swapByReference(left, right);
    CHECK_MESSAGE(left == 0, "Swapping (-12, 0) by reference should leave 0 on the left");
    CHECK_MESSAGE(right == -12, "Swapping (-12, 0) by reference should leave -12 on the right");
}

TEST_CASE("E3 use a fallback only for a null pointer") {
    int reading = 7;
    CHECK(readingOr(&reading, -1) == 7);
    CHECK(readingOr(nullptr, -1) == -1);
    CHECK(readingOr(nullptr, 42) == 42);
    CHECK_MESSAGE(reading == 7, "Reading 7 with fallback -1 should leave the stored value at 7");
    reading = -12;
    CHECK_MESSAGE(readingOr(&reading, 42) == -12, "Reading -12 with fallback 42 should return -12");
    CHECK_MESSAGE(reading == -12, "Reading -12 with fallback 42 should leave the stored value at -12");
}
