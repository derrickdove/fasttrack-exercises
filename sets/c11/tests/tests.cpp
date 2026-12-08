#include "doctest.h"
#include "instrument_drivers.h"

#include <stdexcept>
#include <type_traits>
#include <utility>

namespace {
class CountingInstrument : public Instrument {
public:
    explicit CountingInstrument(double value, std::string* trace = nullptr, char label = 'r')
        : value(value), trace_(trace), label_(label) {}

    std::string id() const override { return "counter"; }

    double read() override {
        ++calls;
        if (trace_) {
            trace_->push_back(label_);
        }
        return value;
    }

    ~CountingInstrument() override { ++destructions; }

    double value;
    int calls = 0;
    inline static int destructions = 0;

private:
    std::string* trace_;
    char label_;
};

class UnavailableInstrument : public Instrument {
public:
    explicit UnavailableInstrument(std::string* trace = nullptr) : trace_(trace) {}

    std::string id() const override { return "unavailable"; }

    double read() override {
        if (trace_) {
            trace_->push_back('!');
        }
        throw std::runtime_error("instrument is unavailable");
    }

private:
    std::string* trace_;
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

    FakeDmm empty("backup meter", {});
    CHECK(empty.id() == "backup meter");
    CHECK_THROWS_AS(empty.read(), std::out_of_range);

    FakeDmm backup("standby", {-8.0, 0.0, 4.25});
    CHECK(backup.id() == "standby");
    CHECK(backup.read() == -8.0);
    CHECK(backup.read() == 0.0);
    CHECK(backup.read() == 4.25);
    CHECK_THROWS_AS(backup.read(), std::out_of_range);

    FakeSupply trim("Trim supply", -2.75);
    CHECK(trim.id() == "Trim supply");
    CHECK(trim.read() == -2.75);
    CHECK(trim.read() == -2.75);
    CHECK(power.read() == 5.0);
}

TEST_CASE("E2 read each instrument once and retain the owners in order") {
    std::string readOrder;
    std::vector<std::unique_ptr<Instrument>> instruments;
    CHECK(readAll(instruments).empty());

    auto first = std::make_unique<CountingInstrument>(-0.5, &readOrder, 'A');
    auto second = std::make_unique<CountingInstrument>(5.0, &readOrder, 'B');
    auto* firstFake = first.get();
    auto* secondFake = second.get();
    instruments.push_back(std::move(first));
    instruments.push_back(std::move(second));

    const std::vector<double> expected{-0.5, 5.0};
    CHECK(readAll(instruments) == expected);
    CHECK_MESSAGE(readOrder == "AB", "Expected one read from A followed by one from B");
    REQUIRE(instruments.size() == 2);
    REQUIRE(instruments[0].get() == firstFake);
    REQUIRE(instruments[1].get() == secondFake);
    CHECK(firstFake->calls == 1);
    CHECK(secondFake->calls == 1);

    readOrder.clear();
    auto unavailable = std::make_unique<UnavailableInstrument>(&readOrder);
    const auto* unavailableFake = unavailable.get();
    instruments.insert(instruments.begin() + 1, std::move(unavailable));
    CHECK_THROWS_WITH_AS(readAll(instruments), "instrument is unavailable", std::runtime_error);
    CHECK_MESSAGE(readOrder == "A!", "Expected A then the throwing instrument, with no read from B");
    REQUIRE(instruments.size() == 3);
    REQUIRE(instruments[0].get() == firstFake);
    REQUIRE(instruments[1].get() == unavailableFake);
    REQUIRE(instruments[2].get() == secondFake);
    CHECK(firstFake->calls == 2);
    CHECK(secondFake->calls == 1);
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
