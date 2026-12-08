#include "doctest.h"
#include "bench_ownership.h"

TEST_CASE("E1 copy samples into independent buffers") {
    SampleBuffer original({1.5, -2.0});
    SampleBuffer copy(original);
    SampleBuffer assigned({99.0});
    CHECK(&(assigned = original) == &assigned);

    REQUIRE(copy.size() == 2);
    REQUIRE(assigned.size() == 2);
    CHECK(copy.at(0) == 1.5);
    CHECK(copy.at(1) == -2.0);
    CHECK(assigned.at(0) == 1.5);
    CHECK(assigned.at(1) == -2.0);

    copy.append(3.5);
    original.append(4.5);
    CHECK(copy.at(2) == 3.5);
    CHECK(original.at(2) == 4.5);
    CHECK(assigned.size() == 2);
}

TEST_CASE("E1 move samples and reuse the empty source") {
    SampleBuffer original({4.5, -2.0});
    SampleBuffer moved(std::move(original));
    CHECK(original.size() == 0);
    original.append(-1.0);
    REQUIRE(original.size() == 1);
    CHECK(original.at(0) == -1.0);
    REQUIRE(moved.size() == 2);
    CHECK(moved.at(0) == 4.5);
    CHECK(moved.at(1) == -2.0);

    CHECK(&(original = std::move(moved)) == &original);
    CHECK(moved.size() == 0);
    REQUIRE(original.size() == 2);
    CHECK(original.at(0) == 4.5);
    CHECK(original.at(1) == -2.0);
    auto& same = original;
    original = std::move(same);
    REQUIRE(original.size() == 2);
    CHECK(original.at(0) == 4.5);
    CHECK(original.at(1) == -2.0);
}

TEST_CASE("E2 borrow an instrument or transfer its owner") {
    const Instrument spare{"spare"};
    CHECK(instrumentName(spare) == "spare");
    CHECK(retireInstrument(nullptr).empty());

    const std::string name = "Channel 37 / Trim";
    auto owner = makeInstrument(name);
    auto second = makeInstrument(name);
    auto unnamed = makeInstrument("");
    REQUIRE_MESSAGE(owner != nullptr, "The factory should return an owner for ", name);
    REQUIRE(second != nullptr);
    REQUIRE(unnamed != nullptr);
    CHECK(owner->name == name);
    CHECK(unnamed->name == "");
    CHECK(owner.get() != second.get());
    const Instrument* address = owner.get();
    CHECK(instrumentName(*owner) == name);
    CHECK(owner.get() == address);
    const auto beforeRetire = Instrument::destructions;
    CHECK(retireInstrument(std::move(owner)) == name);
    CHECK(owner == nullptr);
    CHECK(Instrument::destructions == beforeRetire + 1);
    CHECK(second->name == name);
}

TEST_CASE("E3 own and remove rack instruments by exact name") {
    Rack rack;
    const Rack& view = rack;
    CHECK(view.find("scope") == nullptr);
    CHECK_FALSE(rack.remove("scope"));
    CHECK_FALSE(rack.add(nullptr));

    auto scope = std::make_unique<Instrument>("scope");
    const Instrument* address = scope.get();
    const auto beforeAdd = Instrument::destructions;
    REQUIRE(rack.add(std::move(scope)));
    CHECK(scope == nullptr);
    REQUIRE(Instrument::destructions == beforeAdd);
    REQUIRE(view.find("scope") == address);
    auto duplicate = std::make_unique<Instrument>("scope");
    const auto beforeReject = Instrument::destructions;
    CHECK_FALSE(rack.add(std::move(duplicate)));
    CHECK(duplicate == nullptr);
    CHECK(Instrument::destructions == beforeReject + 1);
    REQUIRE(rack.add(std::make_unique<Instrument>("Scope")));
    REQUIRE(rack.add(std::make_unique<Instrument>("")));
    const Instrument* stored = view.find("scope");
    REQUIRE(stored != nullptr);
    REQUIRE(stored == address);
    const Instrument* upper = view.find("Scope");
    REQUIRE(upper != nullptr);
    CHECK(upper->name == "Scope");
    CHECK(view.find("") != nullptr);
    CHECK(view.find("meter") == nullptr);

    // The lookup's name may alias the object that remove destroys.
    const auto beforeRemove = Instrument::destructions;
    REQUIRE(rack.remove(stored->name));
    CHECK(Instrument::destructions == beforeRemove + 1);
    CHECK(view.find("scope") == nullptr);
    CHECK_FALSE(rack.remove("scope"));
    CHECK(view.find("Scope") == upper);
    CHECK(rack.add(std::make_unique<Instrument>("scope")));
    CHECK(view.find("scope") != nullptr);
}

TEST_CASE("E3 destroy every remaining instrument when the rack leaves scope") {
    const auto beforeRack = Instrument::destructions;
    {
        Rack rack;
        REQUIRE_MESSAGE(rack.add(std::make_unique<Instrument>("left")),
                        "The rack should accept the left instrument");
        REQUIRE_MESSAGE(rack.add(std::make_unique<Instrument>("right")),
                        "The rack should accept the right instrument");
        CHECK_MESSAGE(Instrument::destructions == beforeRack,
                      "Both instruments should stay alive while the rack exists");
    }
    CHECK_MESSAGE(Instrument::destructions - beforeRack == 2,
                  "Leaving the rack's scope should destroy both remaining instruments");
}
