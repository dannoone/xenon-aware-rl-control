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

    // === 4. STABILITY: unsafe settings must throw, safe ones don't === //

    // throw condition: throw if dt * |rho_ext - beta| / Lambda > 1.5
    check("guard: dt = 0.02 at -1$ throws", throws(-1.0 * p.beta, 0.02, p, y0) ? 1 : 0, 1, 0, failures);        // 0.02 * |-0.006502 - 0.006502| / 1e-4 = 2.60 : THROWS
    check("guard: dt = 0.01 at -2.5$ throws", throws(-2.5 * p.beta, 0.01, p, y0) ? 1 : 0, 1, 0, failures);      // 0.01 * |-0.016255 - 0.006502| / 1e-4 =  2.28 : THROWS
    check("guard: dt = 0.01 at 0$ is allowed", throws(0, 0.01, p, y0) ? 1 : 0, 0, 0, failures);                 // 0.01 * |0 - 0.006502| / 1e-4 = 0.65 : ALLOWED
    check("guard: dt = 0.01 at -1$ is allowed", throws(-1.0 * p.beta, 0.01, p, y0) ? 1 : 0, 0, 0, failures);    // 0.01 * |-0.006502 - 0.005602| / 1e-4 = 1.30 : ALLOWED

    // === 5. SHUTDOWN WINDOW (rod held at -1$) === //

    // making sure all values stay finite until env would terminate
    {
        State z = y0; // starting at steady-state/equilibrium
        double rho_rod = -1.0 * p.beta; // getting -1$ as absolute reactivity, not dollars
        int k_hit = -1; // init to record step where n first goes below 0.05 (will be shutdown criterion for env)
        bool all_finite = true; // will flip to false if/when any infinite/NaN exists

        for (int k = 0; k < 720 && k_hit < 0; k++) {   // 720 60 s steps (12 hr episode) AND stop when hit n < 0.05
            z = advance(z, rho_rod, 60.0, 0.01, p);    // one 60s rxr control interval
            
            for (size_t i = 0; i < z.size(); i++) {
                if (!std::isfinite(z[i])) {
                    all_finite = false;
                }
            }

            if (z[n_idx] < 0.05) { // env would terminate here
                k_hit = k;
            }
        }

        check("shutdown: all states finite before n < 0.05", all_finite ? 1.0 : 0.0, 1.0, 0.5, failures);
        check("shutdown: n reaches 0.05 within 12h", k_hit >= 0 ? 1.0 : 0.0, 1.0, 0.5, failures);
    }

    cout << "\n" << failures << " check(s) failed\n";
    return failures == 0 ? 0 : 1;
}