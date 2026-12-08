#include "doctest.h"
#include "../starter/reading.h"

#include <type_traits>

namespace {
template <class T, class = void>
constexpr bool hasConstVolts = false;

template <class T>
constexpr bool hasConstVolts<T, std::void_t<
    decltype(static_cast<double (T::*)() const>(&T::volts))>> = true;

template <class T, class = void>
constexpr bool hasConstHasLabel = false;

template <class T>
constexpr bool hasConstHasLabel<T, std::void_t<
    decltype(static_cast<bool (T::*)(const std::string&) const>(&T::hasLabel))>> = true;

template <class T, class = void>
constexpr bool hasConstWithin = false;

template <class T>
constexpr bool hasConstWithin<T, std::void_t<
    decltype(static_cast<bool (T::*)(double, double) const>(&T::within))>> = true;
}

TEST_CASE("E1 read the stored voltage repeatedly without changing it") {
    [](const auto& reading) {
        using T = std::decay_t<decltype(reading)>;
        if constexpr (hasConstVolts<T>) {
            CHECK(reading.volts() == doctest::Approx(2.5));
            CHECK(reading.volts() == doctest::Approx(2.5));
            const T negative(-1.25, "AUX");
            CHECK_MESSAGE(negative.volts() == doctest::Approx(-1.25),
                          "A reading constructed with -1.25 V should return -1.25 V");
            CHECK_MESSAGE(negative.volts() == doctest::Approx(-1.25),
                          "Querying the -1.25 V reading again should still return -1.25 V");
        } else {
            FAIL_CHECK("Expected signature: double volts() const");
        }
    }(Reading(2.5, "CH-1"));
}

TEST_CASE("E2 compare the label without changing the caller's string") {
    [](const auto& reading) {
        using T = std::decay_t<decltype(reading)>;
        if constexpr (hasConstHasLabel<T>) {
            const std::string match = "CH-1";
            const std::string other = "CH-2";
            CHECK(reading.hasLabel(match));
            CHECK_FALSE(reading.hasLabel(other));
            CHECK(match == "CH-1");
            CHECK(other == "CH-2");
            CHECK_FALSE_MESSAGE(reading.hasLabel("ch-1"), "CH-1 should reject the lowercase label ch-1");
            const T auxiliary(2.5, "AUX");
            std::string candidate = "AUX";
            CHECK_MESSAGE(auxiliary.hasLabel(candidate), "AUX should match the candidate AUX");
            CHECK_MESSAGE(candidate == "AUX", "Matching AUX against AUX should leave the candidate unchanged");
            CHECK_FALSE_MESSAGE(auxiliary.hasLabel(match), "AUX should reject the candidate CH-1");
            CHECK_MESSAGE(auxiliary.hasLabel(candidate), "After checking CH-1, AUX should still match AUX");
        } else {
            FAIL_CHECK("Expected signature: bool hasLabel(const std::string&) const");
        }
    }(Reading(2.5, "CH-1"));
}

TEST_CASE("E3 include the limits when checking a voltage range") {
    [](const auto& reading) {
        using T = std::decay_t<decltype(reading)>;
        if constexpr (hasConstWithin<T>) {
            CHECK(reading.within(2.5, 3.0));
            CHECK(reading.within(2.0, 2.5));
            CHECK(reading.within(2.5, 2.5));
            CHECK_FALSE(reading.within(0.0, 2.0));
            CHECK_FALSE(reading.within(3.0, 4.0));
            const T negative(-1.25, "AUX");
            CHECK_MESSAGE(negative.within(-1.5, -1.0), "-1.25 V should be within [-1.5, -1.0]");
            CHECK_FALSE_MESSAGE(negative.within(2.0, 2.5), "-1.25 V should be outside [2.0, 2.5]");
        } else {
            FAIL_CHECK("Expected signature: bool within(double, double) const");
        }
    }(Reading(2.5, "CH-1"));
}
