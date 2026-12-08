#pragma once

#include <cstddef>
#include <memory>
#include <string>
#include <utility>
#include <vector>

class SampleBuffer {
public:
    explicit SampleBuffer(std::vector<double> samples) : samples_(std::move(samples)) {}

    SampleBuffer(const SampleBuffer& other);
    SampleBuffer& operator=(const SampleBuffer& other);
    SampleBuffer(SampleBuffer&& other) noexcept;
    SampleBuffer& operator=(SampleBuffer&& other) noexcept;

    void append(double sample) { samples_.push_back(sample); }
    std::size_t size() const { return samples_.size(); }
    double at(std::size_t index) const { return samples_.at(index); }

private:
    std::vector<double> samples_;
};

struct Instrument {
    explicit Instrument(std::string instrument_name) : name(std::move(instrument_name)) {}

    const std::string name;

    // Tests observe destruction without changing unique_ptr ownership.
    inline static thread_local std::size_t destructions = 0;
    ~Instrument() { ++destructions; }
};

std::unique_ptr<Instrument> makeInstrument(std::string name);
std::string instrumentName(const Instrument& instrument);
std::string retireInstrument(std::unique_ptr<Instrument> instrument);

class Rack {
public:
    bool add(std::unique_ptr<Instrument> instrument);
    bool remove(const std::string& name);
    const Instrument* find(const std::string& name) const;

private:
    std::vector<std::unique_ptr<Instrument>> instruments_;
};
