#include "bench_readings.h"

// E1
std::unordered_map<std::string, int> countFaultCodes(const ReadingBatch<std::string>& /*codes*/) {
    return {};
}

// E2
bool has_duplicate(const ReadingBatch<int>& /*sampleIds*/) {
    return false;
}

// E3
std::vector<BenchReading> latestReadingsPerChannel(std::vector<BenchReading> /*readings*/, int /*k*/) {
    return {};
}
