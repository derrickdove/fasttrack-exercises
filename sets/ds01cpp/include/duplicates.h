#pragma once

#include <cstddef>
#include <functional>
#include <optional>
#include <string>
#include <vector>

struct ReadingOperations {
    std::size_t hashes = 0;
    std::size_t equalities = 0;
    std::size_t orderings = 0;
};

// A hashable reading that lets tests count key operations without a timer.
class Reading {
public:
    Reading(int value) : value_(value) {}

    bool operator==(const Reading& other) const {
        ++operations.equalities;
        return value_ == other.value_;
    }

    bool operator<(const Reading& other) const {
        ++operations.orderings;
        return value_ < other.value_;
    }

    inline static thread_local ReadingOperations operations{};

private:
    friend struct std::hash<Reading>;
    int value_;
};

template <>
struct std::hash<Reading> {
    std::size_t operator()(const Reading& reading) const noexcept {
        ++Reading::operations.hashes;
        return std::hash<int>{}(reading.value_);
    }
};

bool has_duplicate(const std::vector<Reading>& readings);
std::optional<std::string> first_repeat(const std::vector<std::string>& codes);
bool repeats_within(const std::vector<int>& readings, int k);
