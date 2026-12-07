#include "instrument.h"

// E1
void Instrument::turnOn() {
}

// E2
void Instrument::turnOff() {
}

// This constructor is supplied.
OutputGuard::OutputGuard(Instrument& instrument) : instrument_(instrument) {
    instrument_.turnOn();
}

// E3
OutputGuard::~OutputGuard() {
}
