/**
 * @file capi.cxx
 * 
 * @author Daniel Noone
 * 
 * @brief Thin C-style wrapper around advance() so that Python can call the function 
 * 
 * @version 0.1
 * 
 * @date 2026-11-28
 * 
 * @copyright Copyright (c) 2026
 * 
 */

 #include <exception>
 #include "advance.hxx"

 extern "C" { // giving everything inside C-style names so Python can find functions by their exact names

    // writing equilibrium state into y_out (11) doubles
    void reactor_steady_state(double* y_out) {
        Params p = make_params();
        State y = steady_state(p);
        for (int i = 0; i < 11; i++) {
            y_out[i] = y[i];
        }
    }

    int reactor_advance(const double* y_in, double rho_rod, double duration, double dt, double* y_out) {
        Params p = make_params();
        State y;

        for (int i = 0; i < 11; i++) {
            y[i] = y_in[i]; // translating back into a State instance
        }

        try {
            y = advance(y, rho_rod, duration, dt, p); // trying to take a duration length step in rxr state
        } catch (const std::exception&) {
            return 1; // exceptions from c++ cannot pass into Python, simply turning into an int code
            // c++ excep would crash Py interpreter, return code will not
        }

        for (int i = 0; i < 11; i++) {
            y_out[i] = y[i]; // back out into double* array
        }

        return 0;
    }
 }