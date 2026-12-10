import json
from pathlib import Path
import numpy as np
from .env import OBS_N, OBS_TARGET, OBS_AHEAD

class FixedRods:
    """Rods never moved, Power simply follows reactor's own feedback"""
    def reset(self):
        pass

    def act(self, obs):
        return np.array([0.0], dtype=np.float32)