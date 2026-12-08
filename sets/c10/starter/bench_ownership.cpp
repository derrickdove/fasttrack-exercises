#include "bench_ownership.h"

// E1
SampleBuffer::SampleBuffer(const SampleBuffer& /*other*/) {
}

SampleBuffer& SampleBuffer::operator=(const SampleBuffer& /*other*/) {
    return *this;
}

SampleBuffer::SampleBuffer(SampleBuffer&& /*other*/) noexcept {
}

SampleBuffer& SampleBuffer::operator=(SampleBuffer&& /*other*/) noexcept {
    return *this;
}

// E2
std::unique_ptr<Instrument> makeInstrument(std::string /*name*/) {
    return nullptr;
}

std::string instrumentName(const Instrument& /*instrument*/) {
    return {};
}

std::string retireInstrument(std::unique_ptr<Instrument> /*instrument*/) {
    return {};
}

// E3
bool Rack::add(std::unique_ptr<Instrument> /*instrument*/) {
    return false;
}

bool Rack::remove(const std::string& /*name*/) {
    return false;
}

const Instrument* Rack::find(const std::string& /*name*/) const {
    return nullptr;
}
