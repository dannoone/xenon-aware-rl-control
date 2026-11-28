#include <iostream>
#include <cmath>
#include <string>
#include "reactor.hxx"
using namespace std;

// Test helper var, running count of failed checks
static int failures = 0;

/**
 * @brief Method compares a computed value to an expected one, prints PASS/FAIL, and increments failed checks
 * 
 * @param name What is being tested
 * @param got Value from code
 * @param want Expected value
 * @param tol tolerance level for comparison
 */
static void check(const string& name, double got, double want, double tol) {
    bool ok = fabs(got - want) <= tol; // only true if got within tol of want
    cout << (ok ? "    PASS " : "    FAIL ") << name << " (got " << got << ", want " << want << ")\n";
    if (!ok) failures++; // inc failures if check FAILS
}


int main () {
    Params p = make_params(); // getting struct of all rxr parameters
    State y0 = steady_state(p);
    State dydt;

    // === 1. derived constants: checking against hand calculated numbers === //

    cout << "Derived Constant Tests" << endl;
    // beta = sum of six delayed fraction beta_i
    check("beta = sum of beta_i", p.beta, 0.006502, 1e-9);

    // steady-state temperatures
    check("Tl_0 matches paper", p.Tl_0, 590.09, 0.01);
    check("Tc_0 = average of Tl_0 amd Te", p.Tc_0, 576.62, 0.01);
    check("Tf_0 matches paper", p.Tf_0, 951.81, 0.01);

    // yield shares add up to 1
    check("f_I + f_x = 1", p.f_I + p.f_X, 1.0, 1e-12);

    // burnout rate b = sigma * phi
    check("b = sigma_X * phi_0", p.b, 3.0e-18 * 3.7e13, 1e-12);

    // k_X from formula
    double k_X_hand = (0.059 + 0.003) / 2.42 * 1.11e-4 / (2.1e-5 + 1.11e-4);
    check("k_X (xenon reactivity coefficient)", p.k_X, k_X_hand, 1e-9);

    // === 2. steady-state: w/ no input every rate must be approx. 0 === //
    cout << "Steady-State Tests" << endl;
    Scenario none = {0.0, 1.0, 500.0}; // D = 0, no rxr input
    dydt.fill(999.0); // filling w/ poison values to easily catch if compute_rates skips any
    compute_rates(0.0, y0, p, none, dydt);
    for (int i = 0; i < 11; i++) {
        check("steady-state rate [" + to_string(i) + "] = 0", dydt[i], 0.0, 1e-12);
    }

    // === 3. reactivity step switches on a t_s === //
    cout << "Reactivity Step Tests" << endl;
    Scenario step = {0.1, 1.0, 500.0}; // +0.1$ step at t = 1s
    dydt.fill(999.0);
    compute_rates(0.5, y0, p, step, dydt); // t = 0.5 s - BEFORE STEP, no changes
    check("before step: dn = 0", dydt[n_idx], 0.0, 1e-9);

    dydt.fill(999.0);
    compute_rates(2, y0, p, step, dydt); // t = 2 s - AFTER STEP
    check("after +0.1$ step: dn = 0.1*beta/Lambda", dydt[n_idx], 0.1 * 0.006502 / 1.0e-4, 1e-6);
    
    // Step changes only rho, only n depends on rho, thus every OTHER state depends on state that has not moved yet
    for (int i = 1; i < 11; i++) {
        check("after +0.1$ step: other rate [" + to_string(i) + "] = 0", dydt[i], 0.0, 1e-12);
    }

    // now testing negative step
    Scenario neg = {-0.1, 1.0, 500.0};
    compute_rates(2.0, y0, p, neg, dydt);
    check("after -0.1$ step: dn is negative", dydt[n_idx], -0.1 * 0.006502 / 1.0e-4, 1e-9);

    // === 4. feedback terms: testing effect of one state var perturbation on dn size and sign === //
    cout << "Feedback Term Tests" << endl;
    State y = y0;
    y[X_idx] = 1.1; // 10% more Xe-135 than equilibrium
    compute_rates(0.0, y, p, none, dydt);
    check("xenon feedback: dn = -k_X*0.1/Lambda", dydt[n_idx], -k_X_hand * 0.1 / 1.0e-4, 1e-9);

    y = y0;
    y[Tf_idx] = p.Tf_0 + 10.0; // fuel 10 K hotter than steady state
    compute_rates(0.0, y, p, none, dydt);
    check("fuel feedback: dn = alpha_f*10/Lambda", dydt[n_idx], -5.0e-5 * 10.0 / 1.0e-4, 1.0e-9);

    y = y0;
    y[Tl_idx] = p.Tl_0 + 10.0; // outlet 10 K hotter
    compute_rates(0.0, y, p, none, dydt);
    check("coolant feedback: dn = alpha_c*5/Lambda", dydt[n_idx], 1.0e-5*5.0/1.0e-4, 1.0e-9);

    // === summary === //
    cout << "\n" << failures << " check(s) failed\n" << endl;

    return failures == 0 ? 0 : 1;
}