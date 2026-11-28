#pragma once
#include <string>
#include "reactor.hxx"
#include "misc_utils.hxx"

// Setting a shared signature for the step functions
using StepFn = State (*)(double, const State&, double, const Params&, const Scenario&);

// --- EULER INTEGRATION --- explicit solver --- //
inline State euler_step(double t, const State & y, double dt, const Params & p, const Scenario & sc) {
    State dydt; // init state instance to store rates

    compute_rates(t, y, p, sc, dydt); // computing rates to use in stepping rxr dt step forward in time

    State y_new;

    for (int i = 0; i <= 10; i++) {
        y_new[i] = y[i] + dydt[i] * dt;
    }

    return y_new;
}

// --- RK4 --- explicit solver --- //
inline State rk4_step(double t, const State & y, double dt, const Params & p, const Scenario & sc) {
    std::cerr << "Error: unimplemented method 'rk4_step()'";
}

// --- function to fetch user spec step function/explicit solver --- //
inline StepFn get_fixed_solver(const std::string & name) {
    std::string name_lower = toLowerCase(name);
    if (name_lower == "euler") {return euler_step;}
    else if (name_lower == "rk4") {std::cerr << "rk4 not implemented yet\n"; return nullptr;} // will change when implement rk4
    else {return nullptr;}
}