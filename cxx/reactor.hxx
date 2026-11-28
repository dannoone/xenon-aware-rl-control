#pragma once
#include <array>

// creating enum to denote which slot of state var array holds which var
enum StateVarIndices {
    n_idx = 0,      // relative pwr n_r
    c0_idx = 1,     // first precursor group: 6 total in slots 1 - 6
    Tf_idx = 7,     // fuel temp (K)
    Tl_idx = 8,     // coolant OUTlet temp (K)
    I_idx = 9,      // relative I-135 
    X_idx = 10      // relative Xe-135
};

using State = std::array<double, 11>; // state -> nicknaem for the 11 doubles

// creating struct to hold the params of rxr
struct Params {
    // GROUP A -> Physical Constants
    double beta_i[6];   // delayed fraction of each precursor group i
    double lambda_i[6]; // decay rate of each precursor group i (1/s)
    double Lambda;      // prompt generation time (s)
    double P_0;         // full thermal power (MW)
    double f_f;         // fraction of fission heat deposited into fuel
    double mu_f;        // heat capacity of fuel (MW s/K)   
    double mu_c;        // heat capacity of coolant (MW s/K)
    double Omega;       // fuel-to-coolant conductance (MW/K)
    double M;           // coolant flow heat carrying ablity (MW/K)
    double T_e;         // coolant inlet temp (K)
    double alpha_f;     // fuel reactivity feedback coef (1/K)
    double alpha_c;     // coolant reactivity feedback coef (1/K)
    double gamma_I;     // I-135 yield from fissions -> includes Te-135 parents (which decay to I-135)
    double gamma_X;     // Xe-135 yield from fissions
    double lamb_I;      // I-135 decay rate (1/s)
    double lamb_X;      // Xe-135 decay rate (1/s)
    double sigma_X;     // Xe-135 absorption cross-section (cm^2)
    double phi_0;       // full pwr neutron flux (n/cm^2/s)
    double nu;          // neutrons per fission -> U-235 Thermal

    // Group B -> Derived Constants
    double beta;    // sum of each beta_i -> total neutron fraction from delayed grps
    double Tl_0;    // steady-state coolant output temp (K)
    double Tc_0;    // steady-state coolant avg temp (K)
    double Tf_0;    // steady-state fuel temp (K)
    double b;       // Xe-135 burnout rate @ full pwr, chance per second that one Xe-135 atom absorbs a neutron and is destroyed, at full power (1/s)
    double f_I;     // share of Xe-135 supply from I-135 decay
    double f_X;     // share of Xe-135 supply directly from fission
    double k_X;     // how much reactivity Xe-135 removes per extra unit of Xe
};

// struct for the specific scenario of a run of rxr sim
struct Scenario {
    double D;       // reactivity step size in dollars (SEVERITY), if > 0, power surge
    double t_s;     // time of the step (s) -> when reactivity is added/removed determined by D
    double t_end;   // end of the rxr run (s)
};  


// Method make_params() -> storing the typed in physical constants and computed/derived ones in Params struct
//  Essentially just filling all the values obtained from sources necessary to calc state of rxr at given time and rates

inline Params make_params() { // inline included to avoid mult definition error
    Params p;

    // GROUP A -> values obtained from Chen & Ray, 2020
        // Precursor groups
    p.beta_i[0] = 0.000215;
    p.beta_i[1] = 0.001424;
    p.beta_i[2] = 0.001274;
    p.beta_i[3] = 0.002568;
    p.beta_i[4] = 0.000748;
    p.beta_i[5] = 0.000273;
    p.lambda_i[0] = 0.0124;
    p.lambda_i[1] = 0.0305;
    p.lambda_i[2] = 0.111;
    p.lambda_i[3] = 0.301;
    p.lambda_i[4] = 1.14;
    p.lambda_i[5] = 3.01;
    p.Lambda = 1.0e-4;

        // Thermal Model
    p.P_0 = 2500.0;
    p.f_f = 0.98;
    p.mu_f = 26.3;
    p.mu_c = 70.5;
    p.Omega = 6.53;
    p.M = 92.8;
    p.T_e = 563.15;
    p.alpha_f = -5.0e-5;
    p.alpha_c = 1.0e-5;

        // Iodine & Xenon (MRT for phi_0 and DOE for nu)
    p.gamma_I = 0.059;
    p.gamma_X = 0.003;
    p.lamb_I = 2.9e-5;
    p.lamb_X = 2.1e-5;
    p.sigma_X = 3.0e-18;
    p.phi_0 = 3.7e13;
    p.nu = 2.42;

    // GROUP B -> calculating derived constants
    p.beta = 0.0;
    for (int i = 0; i < 6; i++) {
        p.beta += p.beta_i[i];
    }

        // steady-state temps
    p.Tl_0 = p.T_e + p.P_0 / p.M;
    p.Tc_0 = .5 * (p.Tl_0 + p.T_e);
    p.Tf_0 = p.Tc_0 + (p.f_f * p.P_0) / p.Omega;

        // Xenon consts
    p.b = p.sigma_X * p.phi_0;
    double gam_sum = p.gamma_I + p.gamma_X;
    p.f_I = p.gamma_I / gam_sum;
    p.f_X = p.gamma_X / gam_sum;
    p.k_X = gam_sum / p.nu * p.b / (p.lamb_X + p.b);

    return p;
}

inline State steady_state(const Params& p) { // Settting starting state vars of rxr to what they would be at steady state
    State y;
    y.fill(1.0); // all to 1
    y[Tf_idx] = p.Tf_0; // overwrite for coolant and fuel temps
    y[Tl_idx] = p.Tl_0;

    return y;
}

// SCRIPTED REACTIVITY INPUT -> 0 b4 t_s, then D dollars (converted to absolute reactivity)
inline double rho_ext(double t, const Params& p, const Scenario&sc) {
    if (t < sc.t_s) {
        return 0.0;
    }
    return sc.D * p.beta;
}

inline void compute_rates(double t, const State& y, const Params& p, const Scenario& sc, State & dydt) {
    
    // Calc helper values needed for rate calcs
    const double Tc = 0.5 * (y[Tl_idx] + p.T_e); // avg coolant temp
    const double rho = rho_ext(t, p, sc) + p.alpha_f * (y[Tf_idx] - p.Tf_0) // total reactivity, rho = 0 at starting state
                     + p.alpha_c * (Tc - p.Tc_0) 
                     - p.k_X * (y[X_idx] - 1.0); 
    const double P = p.P_0 * y[n_idx]; // heat produced in MW 
    const double Q_fc = p.Omega * (y[Tf_idx] - Tc); // heat flowing from fuel to coolant
    const double Q_out = p.M * (y[Tl_idx] - p.T_e); // heat carried away by coolant flow


    // Calc and store 11 rates -> need dydt struct prior outisde methoid
    double delayedNSupply = 0.0;
    for (int i = 0; i < 6; i++) {
        delayedNSupply += p.beta_i[i] * y[c0_idx + i];
    }
    dydt[n_idx] = (rho - p.beta) / p.Lambda * y[n_idx] + delayedNSupply /p.Lambda; // relative power rate

    for (int i = 0; i < 6; i++) {
        dydt[c0_idx + i] = p.lambda_i[i] * (y[n_idx] - y[c0_idx + i]); // precursor rates
    }

    dydt[Tf_idx] = (p.f_f * P - Q_fc) / p.mu_f;
    dydt[Tl_idx] = ((1 - p.f_f) * P + Q_fc - Q_out) / p.mu_c;

    dydt[I_idx] = p.lamb_I * (y[n_idx] - y[I_idx]);
    dydt[X_idx] = (p.lamb_X + p.b) * (p.f_X * y[n_idx] + p.f_I * y[I_idx]) - (p.lamb_X + p.b * y[n_idx]) * y[X_idx];
}