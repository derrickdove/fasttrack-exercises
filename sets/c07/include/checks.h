#pragma once

#include <vector>

using Check = bool (*)(int);

bool isPositive(int reading);
int countPasses(const std::vector<int>& readings, Check check);
int countNearZero(const std::vector<int>& readings);
