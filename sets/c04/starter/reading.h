#pragma once

#include <string>

class Reading {
public:
    Reading(double volts, const std::string& label);

    // E1
    double volts() {
        volts_ += 1.0;
        return volts_;
    }

    // E2
    bool hasLabel(std::string& candidate) const {
        candidate += "?";
        return candidate == label_;
    }

    // E3
    bool within(double low, double high) {
        return volts_ > low && volts_ < high;
    }

private:
    double volts_;
    std::string label_;
};
