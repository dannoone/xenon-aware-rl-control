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