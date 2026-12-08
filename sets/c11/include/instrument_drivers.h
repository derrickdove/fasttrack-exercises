#pragma once

#include <cstddef>
#include <memory>
#include <string>
#include <vector>

class Instrument {
public:
    virtual std::string id() const = 0;
    virtual double read() = 0;
    virtual ~Instrument() = default;
};

class FakeDmm : public Instrument {
public:
    FakeDmm(std::string id, std::vector<double> readings);

    std::string id() const override;
    double read() override;

private:
    std::string id_;
    std::vector<double> readings_;
    std::size_t next_ = 0;
};

class FakeSupply : public Instrument {
public:
    FakeSupply(std::string id, double voltage);

    std::string id() const override;
    double read() override;

private:
    std::string id_;
    double voltage_;
};

std::vector<double> readAll(std::vector<std::unique_ptr<Instrument>>& instruments);

class Station {
public:
    explicit Station(Instrument& instrument);

    bool withinLimits(double low, double high);

private:
    Instrument& instrument_;
};
