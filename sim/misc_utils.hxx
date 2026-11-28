#pragma once
#include <algorithm>
#include <stdexcept>
#include <cctype>
#include <string>
#include <filesystem>
#include <iostream>
#include <sstream>
#include <fstream>
#include <iomanip>

inline std::string toLowerCase(std::string raw) {
    std::transform(raw.begin(), raw.end(), raw.begin(),
                [](unsigned char c) {return tolower(c); });
    return raw;
}

static void check(const std::string& name, double got, double want, double tol, int failures) {
    bool ok = std::fabs(got - want) <= tol; // only true if got within tol of want
    std::cout << (ok ? "    PASS " : "    FAIL ") << name << " (got " << got << ", want " << want << ")\n";
    if (!ok) failures++; // inc failures if check FAILS
}