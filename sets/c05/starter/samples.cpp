#include "samples.h"

// E1
int captureSample(int /*measured*/) {
    // The old pointer-returning version ended with: return &sample;
    return 0;
}

// E2
std::vector<int> makeSamples(int first, int /*second*/) {
    return {first};
}

// E3
std::unique_ptr<int> makeOwnedSample(int /*measured*/) {
    return nullptr;
}
