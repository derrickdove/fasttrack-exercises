#include "doctest.h"
#include "instrument.h"

#include <stdexcept>

TEST_CASE("E1 switch instrument output on") {
    Instrument instrument;
    CHECK_FALSE(instrument.isOn());
    instrument.turnOn();
    CHECK(instrument.isOn());
    instrument.turnOn();
    CHECK(instrument.isOn());
}

TEST_CASE("E2 switch instrument output off") {
    Instrument instrument(true);
    instrument.turnOff();
    CHECK_FALSE(instrument.isOn());
    instrument.turnOff();
    CHECK_FALSE(instrument.isOn());
}

TEST_CASE("E3 switch output off at normal scope exit") {
    Instrument instrument(true);
    {
        OutputGuard guard(instrument);
        CHECK(instrument.isOn());
    }
    CHECK_FALSE(instrument.isOn());
}

TEST_CASE("E3 switch output off when an exception leaves the scope") {
    Instrument instrument(true);
    CHECK_THROWS_AS(([&instrument] {
        OutputGuard guard(instrument);
        CHECK(instrument.isOn());
        throw std::runtime_error("measurement failed");
    }()), std::runtime_error);
    CHECK_FALSE(instrument.isOn());
}
