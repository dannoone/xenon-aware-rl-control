# This file will hold every design choice that is not core reactor physics.
# Other files will import names from here so that values are not hard-coded everywhere.
# Makes it so changing a constant is easy, change it here, changes everywhere where it is referenced. 

# Model Constant: Total delayed neutron fraction, sum of six beta_i [CR]
BETA = 0.006502 

# Time Constants
CONTROL_DT = 60.0 # agent acts this once every CONTROL_DT seconds
EPISODE_LENGTH_HOURS = 12 # how many hours to run
EPISODE_STEPS = int(EPISODE_LENGTH_HOURS * 3600 / CONTROL_DT) # How many steps of CONTROL_DT needed to reach desired simulated episode length EPISODE_LENGTH_HOURS
DT_SIM = 0.005 # inner Euler step size, Euler onlu stable if dt_sim * decay_rate < 2

# Rod/Actuator Constants
RHO_MAX = 0.5 * BETA # max reactivity with rods fully withdrawn is 0.5 * BETA: +0.5 (kept below 1$, prompt critical)
RHO_MIN = -2.5 * BETA # min reactivity with rods fully inserted is -2.5 * BETA: -2.5 (enough to shut rxr down)
ROD_WORTH = RHO_MAX - RHO_MIN # assuming linear worth, total swing of rod, 3$
INSERTION_0 = RHO_MAX / ROD_WORTH # pos where rod reactivty is exactly 0, 0.5 / 3 = 0.1667. Every episode starts here, rxr starts at equil where nothing needs correcting
RATE_LIMIT_DOLLARS = 0.1 # most rods can move per step in dollars
INSERTION_RATE = RATE_LIMIT_DOLLARS * BETA / ROD_WORTH # Same limit as RATE_LIMIT_DOLLARS as fraction of travel, 0.0333 per step, end to end takes 30 steps, 30 mins simulated time

# Safety Limits
N_SHUTDOWN = 0.05 # relative power below 5%, plant has left power operation (NUREG-1431)
N_MAX = 1.09 # abive 109% of rated power is trip setpoint (NRC LSSS)
# ** BOTH END EPISODE AS VIOLATION **

# Reward
ALIVE_BONUS = 1.0 # asserts that surviving is always worth more than crashing
W_MOVE = 0.05 # smoothing penalty
C_VIOLATION = 10.0 # on violation, single step's reward is replaced with -10

# Observation Constants
LOOKAHEAD_STEPS = 10 # controller sees demand 10 mins ahead
TEMP_SCALE = 100.0 # temp are at a different scale, to keep normal scale temps fed into NN as T - T_steady / TEMP_SCALE

# Demand Profile Constants
LEVEL_MIN = 0.5
LEVEL_MAX = 1.0 # boundaries of generated demand profiles
RAMP_MIN, RAMP_MAX = 30, 90
HOLD_MIN, HOLD_MAX = 30, 120

# SEEDS
N_TRAIN_PROFILES = 10000
EVAL_SEED_START = 10000
N_EVAL_PROFILES = 100