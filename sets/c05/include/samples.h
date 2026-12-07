#pragma once

#include <memory>
#include <vector>

int captureSample(int measured);
std::vector<int> makeSamples(int first, int second);
std::unique_ptr<int> makeOwnedSample(int measured);
