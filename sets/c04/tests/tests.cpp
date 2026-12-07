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
        } else {
            FAIL_CHECK("Expected signature: bool within(double, double) const");
        }
    }(Reading(2.5, "CH-1"));
}
