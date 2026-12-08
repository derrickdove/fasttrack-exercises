#pragma once

#include <string>
#include <unordered_map>
#include <vector>

struct BenchReading {
    int channel;
    int time;

    bool operator==(const BenchReading&) const = default;
};

std::unordered_map<std::string, int> countFaultCodes(const std::vector<std::string>& codes);
bool has_duplicate(const std::vector<int>& sampleIds);
std::vector<BenchReading> latestReadingsPerChannel(std::vector<BenchReading> readings, int k);
