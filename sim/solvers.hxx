#pragma once
#include <string>
#include "reactor.hxx"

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