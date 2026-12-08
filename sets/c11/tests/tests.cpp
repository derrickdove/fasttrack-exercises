#include "doctest.h"
#include "instrument_drivers.h"

#include <stdexcept>
#include <type_traits>
#include <utility>

namespace {
class CountingInstrument : public Instrument {
public:
    explicit CountingInstrument(double value) : value(value) {}

    std::string id() const override { return "counter"; }

    double read() override {
        ++calls;
        return value;
    }

    ~CountingInstrument() override { ++destructions; }

    double value;
    int calls = 0;
    inline static int destructions = 0;
};

class UnavailableInstrument : public Instrument {
public:
    std::string id() const override { return "unavailable"; }

    double read() override {
        throw std::runtime_error("instrument is unavailable");
    }
};
}

static_assert(std::is_abstract_v<Instrument>);
static_assert(std::has_virtual_destructor_v<Instrument>);

TEST_CASE("E1 read through the shared interface with two concrete drivers") {
    FakeDmm dmm("DMM-1", {1.25, -0.5});
    FakeSupply supply("PSU-1", 5.0);
    Instrument& meter = dmm;
    Instrument& power = supply;
    const Instrument& meterId = meter;
    const Instrument& powerId = power;

    CHECK(meterId.id() == "DMM-1");
    CHECK(powerId.id() == "PSU-1");
    CHECK(meter.read() == 1.25);
    CHECK(meter.read() == -0.5);
    CHECK_THROWS_AS(meter.read(), std::out_of_range);
    CHECK_THROWS_AS(meter.read(), std::out_of_range);
    CHECK(power.read() == 5.0);
    CHECK(power.read() == 5.0);

    FakeDmm empty("DMM-2", {});
    CHECK_THROWS_AS(empty.read(), std::out_of_range);
}

TEST_CASE("E2 read each instrument once and retain the owners in order") {
    std::vector<std::unique_ptr<Instrument>> instruments;
    CHECK(readAll(instruments).empty());

    auto first = std::make_unique<CountingInstrument>(-0.5);
    auto second = std::make_unique<CountingInstrument>(5.0);
    auto* firstFake = first.get();
    auto* secondFake = second.get();
    instruments.push_back(std::move(first));
    instruments.push_back(std::move(second));

    const std::vector<double> expected{-0.5, 5.0};
    CHECK(readAll(instruments) == expected);
    REQUIRE(instruments.size() == 2);
    REQUIRE(instruments[0].get() == firstFake);
    REQUIRE(instruments[1].get() == secondFake);
    CHECK(firstFake->calls == 1);
    CHECK(secondFake->calls == 1);

    auto unavailable = std::make_unique<UnavailableInstrument>();
    const auto* unavailableFake = unavailable.get();
    instruments.push_back(std::move(unavailable));
    CHECK_THROWS_WITH_AS(readAll(instruments), "instrument is unavailable", std::runtime_error);
    REQUIRE(instruments.size() == 3);
    REQUIRE(instruments[0].get() == firstFake);
    REQUIRE(instruments[1].get() == secondFake);
    REQUIRE(instruments[2].get() == unavailableFake);
    CHECK(firstFake->calls == 2);
    CHECK(secondFake->calls == 2);
}

TEST_CASE("E3 check limits with one injected read and destroy through the base") {
    CountingInstrument fake(2.0);
    Station station(fake);
    CHECK(fake.calls == 0);

    CHECK(station.withinLimits(2.0, 4.0));
    CHECK(fake.calls == 1);
    fake.value = 4.0;
    CHECK(station.withinLimits(2.0, 4.0));
    CHECK(fake.calls == 2);
    fake.value = 4.5;
    CHECK_FALSE(station.withinLimits(2.0, 4.0));
    CHECK(fake.calls == 3);
    fake.value = 1.5;
    CHECK_FALSE(station.withinLimits(2.0, 4.0));
    CHECK(fake.calls == 4);

    UnavailableInstrument unavailable;
    Station unavailableStation(unavailable);
    CHECK_THROWS_WITH_AS(unavailableStation.withinLimits(2.0, 4.0),
                         "instrument is unavailable", std::runtime_error);

    const int before = CountingInstrument::destructions;
    std::unique_ptr<Instrument> owned = std::make_unique<CountingInstrument>(0.0);
    owned.reset();
    CHECK(CountingInstrument::destructions == before + 1);
}
