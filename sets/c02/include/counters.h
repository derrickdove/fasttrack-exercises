#pragma once

#include <string>

int nextCallNumber();
std::string channelLabel(int channel);

class Channel {
public:
    Channel();
    ~Channel();

    Channel(const Channel&) = delete;
    Channel& operator=(const Channel&) = delete;

    static int liveCount();

private:
    static int liveCount_;
};
