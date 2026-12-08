#pragma once

#include <cstddef>
#include <vector>

class SampleBuffer {
public:
    explicit SampleBuffer(std::size_t capacity);
    void push(double sample);
    std::size_t size() const;
    double latest() const;
    double at(std::size_t index) const;
    double mean() const;

private:
    friend struct SampleBufferTestAccess;

    std::vector<double> samples_;
    std::size_t capacity_;
    std::size_t next_ = 0;
};

struct Limits {
    double minimum;
    double maximum;
};

struct Result {
    bool pass;
    std::vector<std::size_t> bad_indexes;
};

class LimitChecker {
public:
    explicit LimitChecker(Limits limits);
    Result check(const SampleBuffer& buffer) const;

private:
    Limits limits_;
};

class Supply {
public:
    virtual ~Supply() = default;
    virtual void setOutput(bool enabled) noexcept = 0;
    virtual double readSample() = 0;
};

class OutputSession {
public:
    explicit OutputSession(Supply& supply) noexcept;
    ~OutputSession() noexcept;

    OutputSession(const OutputSession&) = delete;
    OutputSession& operator=(const OutputSession&) = delete;

    Result run(std::size_t count, SampleBuffer& buffer, const LimitChecker& checker);

private:
    Supply& supply_;
};
