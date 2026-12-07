#include "doctest.h"
#include "counters.h"

TEST_CASE("E1 retain a call count between calls") {
    CHECK(nextCallNumber() == 1);
    CHECK(nextCallNumber() == 2);
    CHECK(nextCallNumber() == 3);
}

TEST_CASE("E2 format labels through the helper") {
    CHECK(channelLabel(2) == "CH-2");
    CHECK(channelLabel(12) == "CH-12");
}

TEST_CASE("E3 count live objects across nested scopes") {
    CHECK(Channel::liveCount() == 0);
    {
        Channel outer;
        CHECK(Channel::liveCount() == 1);
        {
            Channel inner;
            CHECK(Channel::liveCount() == 2);
        }
        CHECK(Channel::liveCount() == 1);
    }
    CHECK(Channel::liveCount() == 0);
}
