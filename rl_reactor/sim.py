from pathlib import Path # to build universal file paths
import ctypes # tool to call compiled libraries
import numpy as np

# poisitions of state vars in vector
N, C0, TF, TL, I, X = 0, 1, 7, 8, 9, 10

# Finding library and loading in
_LIB_PATH = Path(__file__).resolve().parent.parent / "build" / "libreactor.so"
_lib = ctypes.CDLL(str(_LIB_PATH)) # finding and opening the library to call functions from to advance physics spec time into future

# Specifying what each C function looks like
_arr = np.ctypeslib.ndpointer(dtype = np.float64, flags = "C_CONTIGUOUS")
_lib.reactor_steady_state.argtypes = [_arr]
_lib.reactor_advance.argtypes = [_arr, ctypes.c_double, ctypes.c_double, ctypes.c_double, _arr]
_lib.reactor_advance.restype = ctypes.c_int

# defining python-friendly functions for getting steady-state vector, & to advance physics specified time into future

def steady_state():
    y = np.zeros(11) # empty 11 element array
    _lib.reactor_steady_state(y) # filling it with steady state values with C++
    return y

def advance(y, rho_rod, duration, dt):
    out = np.zeros(11) # empty "box" for answer
    code = _lib.reactor_advance(np.ascontiguousarray(y, dtype = np.float64), float(rho_rod), float(duration), float(dt), out)

    if code != 0: # seeing if C++ had error
        raise RuntimeError(f"advance() rejected settings: rho_rod = {rho_rod}, dt = {dt}")

    return out