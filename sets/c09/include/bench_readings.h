#pragma once

#include <algorithm>
#include <cstddef>
#include <initializer_list>
#include <string>
#include <unordered_map>
#include <utility>
#include <vector>

// Provides read-only vector-style access and tracks element reads.
template <class T>
class ReadingBatch {
public:
    ReadingBatch(std::initializer_list<T> values) : values_(values) {}
    explicit ReadingBatch(std::vector<T> values) : values_(std::move(values)) {}

    std::size_t size() const { return values_.size(); }
    bool empty() const { return values_.empty(); }
    std::size_t reads() const { return reads_; }
    // One past the furthest index read, or zero before any reads.
    std::size_t readExtent() const { return readExtent_; }

    const T& operator[](std::size_t index) const {
        ++reads_;
        readExtent_ = std::max(readExtent_, index + 1);
        return values_[index];
    }

    class Iterator {
    public:
        Iterator(const ReadingBatch& batch, std::size_t index) : batch_(batch), index_(index) {}
        const T& operator*() const { return batch_[index_]; }
        Iterator& operator++() {
            ++index_;
            return *this;
        }
        bool operator!=(const Iterator& other) const { return index_ != other.index_; }

    private:
        const ReadingBatch& batch_;
        std::size_t index_;
    };

    Iterator begin() const { return Iterator(*this, 0); }
    Iterator end() const { return Iterator(*this, size()); }

private:
    std::vector<T> values_;
    mutable std::size_t reads_ = 0;
    mutable std::size_t readExtent_ = 0;
};

struct BenchReading {
    int channel;
    int time;

    bool operator==(const BenchReading& other) const {
        return channel == other.channel && time == other.time;
    }
};

std::unordered_map<std::string, int> countFaultCodes(const ReadingBatch<std::string>& codes);
bool has_duplicate(const ReadingBatch<int>& sampleIds);
std::vector<BenchReading> latestReadingsPerChannel(std::vector<BenchReading> readings, int k);
