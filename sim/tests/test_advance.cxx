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

int main () {
    Params p = make_params();
    State y0 = steady_state(p);

    // === 1. EQUILIBRIUM: zero rod reactivity for whole 12 hr episode -> no drift === //
    State y = y0;
    for (int k = 0; k < 720; k++) { // running for 12 hrs (720 minutes)
        y = advance(y, 0.0, 60.0, 0.01, p);
    }

    double drift = 0.0;
    for (int i = 0; i < 11; i++) {
        drift = max(drift, fabs(y[i] - y0[i]) / fabs(y0[i])); // relative change of each variable
    }

    check("12 h at zero reactivity: largest relative drift", drift, 0.0, 1e-9, failures);
}