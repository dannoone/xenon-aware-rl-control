#pragma once
#include <iostream>
#include <cmath>
#include <string>

inline static void check(const std::string& name, double got, double want, double tol, int failures) {
    bool ok = std::fabs(got - want) <= tol; // only true if got within tol of want
    std::cout << (ok ? "    PASS " : "    FAIL ") << name << " (got " << got << ", want " << want << ")\n";
    if (!ok) failures++; // inc failures if check FAILS
}