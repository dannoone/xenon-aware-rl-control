/**
 * @file advance.hxx
 * 
 * @author Daniel Noone
 * 
 * @brief The file will serve as the point where an RL agent's choices reach the physics of the reactor simulator.
 * 
 * @version 0.1
 * @date 2026-11-28
 * 
 * @copyright Copyright (c) 2026
 * 
 */

// agent picks action: "change rod position, reactivity changes by"
// |
// \/
// envt: keeps rod posm clips it to allowed range then calls...
//  advance(): runs physics for 60s wutg rods held fixed , returns new state -> physics engine ticking envt forward one 60 s frame
// |
// \/
// envt: builds observation, computes reward, checks for termination
// |
// \/
// agent sees result and picks next action, only ever sees screen and "presses buttons"

#pragma once
#include <cmath>
#include <stdexcept>   
#include "reactor.hxx"
#include "solvers.hxx"

/**
 * @brief This method serves as the physics engine to return a new state after a certain period that has changed in response to the agent's chosen action.
 * 
 * @param y0 initial state values
 * @param rho_rod change in reactivity done by agent
 * @param duration duration to allow physics to respond prior to showing agent new state
 * @param dt time step
 * @param p system parameters
 * 
 * @return new state after agent action  
 */
inline State advance(const State& y0, double rho_rod, double duration, double dt, const Params& p) {

    if (dt <= 0.0) {
        throw std::invalid_argument("advance: dt must be positive");
    }

    if (dt * std::fabs(rho_rod - p.beta) / p.Lambda > 1.5) {
        throw std::invalid_argument("advance: dt too large for this rod reactivity (past Euler instability limit)");
    }

    if (duration <= 0.0) {
        throw std::invalid_argument("advance: duration must be positive");
    }

    Scenario sc = {rho_rod / p.beta, 0.0, duration};

    long n_steps = std::lround(duration / dt); // how many euler steps fit in interval

    State y = y0; // copy of initial state
    double t = 0.0;

    for (long k = 0; k < n_steps; k++) {
        y = euler_step(t, y, dt, p, sc); // taking a step
        t+= dt; // in
    }

    return y; // giving back the new state, resulting from the input reactivity after a period of length duration where the physics responded

}