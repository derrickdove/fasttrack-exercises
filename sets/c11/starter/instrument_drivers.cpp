#include "instrument_drivers.h"

#include <utility>

FakeDmm::FakeDmm(std::string id, std::vector<double> readings)
    : id_(std::move(id)), readings_(std::move(readings)) {
}

FakeSupply::FakeSupply(std::string id, double voltage)
    : id_(std::move(id)), voltage_(voltage) {
}

// E1
std::string FakeDmm::id() const {
    return {};
}

double FakeDmm::read() {
    return 0.0;
}

std::string FakeSupply::id() const {
    return {};
}

double FakeSupply::read() {
    return 0.0;
}

// E2
std::vector<double> readAll(std::vector<std::unique_ptr<Instrument>>& /*instruments*/) {
    return {};
}

Station::Station(Instrument& instrument) : instrument_(instrument) {
}

// E3
bool Station::withinLimits(double /*low*/, double /*high*/) {
    return false;
}
