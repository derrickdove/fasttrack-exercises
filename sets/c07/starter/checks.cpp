#include "checks.h"

// E1
bool isPositive(int /*reading*/) {
    return false;
}

// E2
int countPasses(const std::vector<int>& /*readings*/, Check /*check*/) {
    return 0;
}

// E3
int countNearZero(const std::vector<int>& readings) {
    return countPasses(readings, isPositive);
}
