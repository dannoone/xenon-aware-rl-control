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
}