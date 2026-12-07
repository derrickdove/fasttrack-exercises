#include "measurements.h"

// E1: This helper discards the fractional part.
static int scaledVolts(int millivolts) {
    return millivolts / 1000;
}

double voltsFromMillivolts(int millivolts) {
    return scaledVolts(millivolts);
}

// E2
double passFraction(int passed, int total) {
    return passed / total;
}

// E3
bool isPassing(double reading, double minimum) {
    return reading > minimum;
}
