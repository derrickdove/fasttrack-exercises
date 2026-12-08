#pragma once

#include <optional>
#include <string>
#include <vector>

bool has_duplicate(const std::vector<int>& readings);
std::optional<std::string> first_repeat(const std::vector<std::string>& codes);
bool repeats_within(const std::vector<int>& readings, int k);
