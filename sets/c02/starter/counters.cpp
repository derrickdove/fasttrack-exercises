#include "counters.h"

// E1
int nextCallNumber() {
    int calls = 0;
    return ++calls;
}

// E2: This helper should be private to this source file.
std::string makeLabel(int channel) {
    return "INPUT-" + std::to_string(channel);
}

std::string channelLabel(int channel) {
    return makeLabel(channel);
}

// E3: This field is shared by all Channel objects.
int Channel::liveCount_ = 0;

Channel::Channel() {
}

Channel::~Channel() {
}

int Channel::liveCount() {
    return liveCount_;
}
