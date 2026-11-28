#include <iostream>
#include <cmath>
#include <algorithm>
#include "advance.hxx"
#include "test_util.hxx"
using namespace std;

// running count of failed checks for advance
int failures = 0;

// helper to return 'true' if advance() throws invalid_argument for the given settings
static bool throws(double rho, double dt, const Params& p, const State& y){
    try {
        advance(y, rho, 60.0, dt, p);
    } catch (const invalid_argument&) {
        return true;
    }

    return false;
}