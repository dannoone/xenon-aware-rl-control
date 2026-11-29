/**
 * @file test_solvers.cxx
 * @author Daniel Noone
 * 
 * @brief This file thoroughly tests the function of the advance() method
 * 
 * @version 0.1
 * 
 * @date 2026-11-28
 * 
 * @copyright Copyright (c) 2026
 * 
 */

#include <iostream>
#include <cmath>
#include "reactor.hxx"
#include "solvers.hxx"
using namespace std;

// method to check if two doubles are "equal" within a tolerance level //
bool close(double a, double b, double tolerance) {
    return std::fabs(a-b) < tolerance;
}

// instantiating a rxr model at steady state for testing
int main() {
Params p = make_params();
State y_0 = steady_state(p);
Scenario sc_reactive = {0.1, 0.0, 2.0}; // adding reactivity in beginning to make sure states change properly, only doing for two steps.

// TESTING EULER INTEGRATION SOLVER
    // *STEP 1*
State y_1 = euler_step(1.0, y_0, 0.001, p, sc_reactive); // t, state, dt, params, scenario

State exp_1 = steady_state(p);
exp_1[n_idx] = 1.006502;

cout << "EULER INTEGRATION TESTS -> D = $0.1 \n  Step 1 Tests:" << endl;;
cout << "    Relative Pwr CHANGED As Expected?  ==> " << (close(y_1[n_idx], exp_1[n_idx], 1e-9) ? "PASS\n" : "FAIL\n");

for (int i = 0;i < 6; i++) {
    cout << "    Precursor Group " << i + 1 << " Did Not Change?  ==> " << (close(y_1[c0_idx + i], exp_1[c0_idx + i], 1e-9) ? "PASS\n" : "FAIL\n");
}

cout << "    Fuel Temperature Did Not Change?   ==> " << (close(y_1[Tf_idx], exp_1[Tf_idx], 1e-9) ? "PASS\n" : "FAIL\n");
cout << "    Output Temperature Did Not Change? ==> " << (close(y_1[Tl_idx], exp_1[Tl_idx], 1e-9) ? "PASS\n" : "FAIL\n");
cout << "    Relative I-135 C. Did Not Change?  ==> " << (close(y_1[I_idx], exp_1[I_idx], 1e-9) ? "PASS\n" : "FAIL\n");
cout << "    Relative X-135 C. Did Not Change?  ==> " << (close(y_1[X_idx], exp_1[X_idx], 1e-9) ? "PASS\n" : "FAIL\n");

    // STEP 2
State y_2 = euler_step(1.001, y_1, 0.001, p, sc_reactive); // t, state, dt, params, scenario

State exp_2 = steady_state(p);
exp_2[n_idx]      = 1.01262351596; // new state values for euler at step 2 -> calculated by hand to make sure of proper functioning
exp_2[c0_idx + 0] = 1.00000008062;
exp_2[c0_idx + 1] = 1.00000019831;
exp_2[c0_idx + 2] = 1.00000072172;
exp_2[c0_idx + 3] = 1.0000019571;
exp_2[c0_idx + 4] = 1.00000741228;
exp_2[c0_idx + 5] = 1.00001957102;
exp_2[Tf_idx]     = p.Tf_0 + 6.057e-4;
exp_2[Tl_idx]     = p.Tl_0 + 4.611e-6;
// not including X and I since will not change significantly over this short of time, too little for tolerance either

cout << "\n  Step 2 Tests:" << endl;
cout << "    Relative Power Changed As Expected?     ==> " << (close(y_2[n_idx], exp_2[n_idx], 1e-9) ? "PASS\n" : "FAIL\n");

for (int i = 0;i < 6; i++) {
    cout << "    Precursor Group " << i + 1 << " Changed As Expected?  ==> " << (close(y_2[c0_idx + i], exp_2[c0_idx + i], 1e-9) ? "PASS\n" : "FAIL\n");
}

cout << "    Fuel Temperature Changed As Expected?   ==> " << (close(y_2[Tf_idx], exp_2[Tf_idx], 1e-6) ? "PASS\n" : "FAIL\n");
cout << "    Output Temperature Changed As Expected? ==> " << (close(y_2[Tl_idx], exp_2[Tl_idx], 1e-6) ? "PASS\n" : "FAIL\n");

    // -- EULER -> HOLDING WITH NO INPUT REACTIVITY TESTS -- //
Scenario none = {0.0, 0.0, 2.0};
State y = steady_state(p);
State start = y; // storing a copy

double t = 0.0;
while (t < none.t_end) {
    y = euler_step(t, y, 0.001, p, none);
    t += 0.001;
}

cout << "\n  HOLD Tests:" << endl;

cout << "    Relative Power Did Not Change?     ==> " << (close(y[n_idx], start[n_idx], 1e-9) ? "PASS\n" : "FAIL\n");

for (int i = 0;i < 6; i++) {
    cout << "    Precursor Group " << i + 1 << " Did Not Change?  ==> " << (close(y[c0_idx + i], start[c0_idx + i], 1e-9) ? "PASS\n" : "FAIL\n");
}

cout << "    Fuel Temperature Did Not Change?   ==> " << (close(y[Tf_idx], start[Tf_idx], 1e-9) ? "PASS\n" : "FAIL\n");
cout << "    Output Temperature Did Not Change? ==> " << (close(y[Tl_idx], start[Tl_idx], 1e-9) ? "PASS\n" : "FAIL\n");
cout << "    Relative I-135 C. Did Not Change?  ==> " << (close(y[I_idx], start[I_idx], 1e-9) ? "PASS\n" : "FAIL\n");
cout << "    Relative X-135 C. Did Not Change?  ==> " << (close(y[X_idx], start[X_idx], 1e-9) ? "PASS\n" : "FAIL\n");

}



