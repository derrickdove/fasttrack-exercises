#include "sample_session.h"

#include <stdexcept>

// E1
SampleBuffer::SampleBuffer(std::size_t capacity) : capacity_(capacity) {
}

void SampleBuffer::push(double /*sample*/) {
}

std::size_t SampleBuffer::size() const {
    return 0;
}

double SampleBuffer::latest() const {
    return 0.0;
}

double SampleBuffer::at(std::size_t /*index*/) const {
    return 0.0;
}

double SampleBuffer::mean() const {
    return 0.0;
}

// E2
LimitChecker::LimitChecker(Limits limits) : limits_(limits) {
}

Result LimitChecker::check(const SampleBuffer& /*buffer*/) const {
    return {false, {}};
}

// E3
OutputSession::OutputSession(Supply& supply) noexcept : supply_(supply) {
}

OutputSession::~OutputSession() noexcept {
}

Result OutputSession::run(std::size_t /*count*/, SampleBuffer& /*buffer*/, const LimitChecker& /*checker*/) {
    return {false, {}};
}
