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

    // === 2. ADVANCE() = MANUAL LOOP: advance() w/ constant 0.1$ input for 2s = Euler loop w/ step scenario === //
    Scenario sc = {0.1, 0.0, 2.0}; // rho_ext, time input, duration of sim
    State manual = y0;
    double t = 0.0;
    for (int k = 0; k < 2000; k++) {
        manual = euler_step(t, manual, 0.001, p, sc); // manual Euler steps
        t+= 0.001;
    }

    State advance_state = advance(y0, 0.1 * p.beta, 2.0, 0.001, p); // steps with advance
    
    double diff = 0.0;
    for (int i = 0; i < 11; i++) {
        diff = max(diff, fabs(advance_state[i] - manual[i]));
    }

    check("advance == manual Euler loop (largest difference)", diff, 0.0, 1e-12, failures);

    // === 3. DIRECTION: more rho_ext ; more power, less rho_ext ; less power === //
    check("rod +0.1$ raises power", advance(y0, 0.1 * p.beta, 60.0, 0.01, p)[n_idx] > 1.0 ? 1 : 0, 1, 0, failures);
    check("rod -0.1$ lowers power", advance(y0, -0.1 * p.beta, 60.0, 0.01, p)[n_idx] < 1.0 ? 1 : 0, 1, 0, failures);
}