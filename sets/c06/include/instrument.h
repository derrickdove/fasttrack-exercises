#pragma once

class Instrument {
public:
    explicit Instrument(bool enabled = false) : enabled_(enabled) {}

    void turnOn();
    void turnOff();
    bool isOn() const { return enabled_; }

private:
    bool enabled_;
};

class OutputGuard {
public:
    explicit OutputGuard(Instrument& instrument);
    ~OutputGuard();

    OutputGuard(const OutputGuard&) = delete;
    OutputGuard& operator=(const OutputGuard&) = delete;

private:
    Instrument& instrument_;
};
