"""
Problem 2: How Does the Taxi App Count the Price? (Particle Swarm Optimization)

Lina uses a taxi app every week. The app does not show how it counts the
price. She kept 8 old receipts: the distance, the time and the price.
She thinks the app uses this rule:

    price = START + PER_KM * km + PER_MINUTE * minutes

We look for the three numbers that fit her receipts best.

Representation: a particle is a list [START, PER_KM, PER_MINUTE].
                Each number has its own range:
                START from 0 to 5, PER_KM from 0 to 2, PER_MINUTE from 0 to 1.
Cost:           MINIMIZE the sum of squared errors
                (real price - rule price) ^ 2

Run:  python 2_taxi_fare.py
"""

import random

# Lina's receipts: (km, minutes, price in $)
receipts = [
    (2.0, 6, 2.75), (3.5, 10, 3.85), (5.0, 12, 4.95), (1.5, 8, 2.60),
    (8.0, 20, 7.20), (6.5, 25, 6.90), (4.0, 9, 3.95), (10.0, 22, 8.40),
]

# The range of each variable: [START, PER_KM, PER_MINUTE]
LOWER = [0.0, 0.0, 0.0]
UPPER = [5.0, 2.0, 1.0]
D = 3                          # number of variables

# The settings of the swarm
NUM_PARTICLES = 20             # N: number of particles
MAX_ROUNDS = 100               # stop after this many rounds
W = 0.7                        # inertia weight
C1 = 1.5                       # weight of the particle's own best place
C2 = 1.5                       # weight of the swarm's best place

# The smallest possible error (found with a formula from statistics).
# The swarm does not know this number. We only use it to check.
BEST_POSSIBLE = 0.0226


# ---------- The problem ----------
def rule_price(position, km, minutes):
    # The price that the rule gives for one ride
    # Put the 3 values of the list into 3 names
    start, per_km, per_minute = position
    return start + per_km * km + per_minute * minutes


def cost(position):
    # Sum of squared errors: a small cost means the rule fits the receipts
    total = 0.0
    # Each receipt has 3 parts: (km, minutes, price)
    for km, minutes, price in receipts:
        error = price - rule_price(position, km, minutes)
        total += error ** 2
    return total


def decode(position):
    # Print the solution in human terms
    start, per_km, per_minute = position
    print(f"  Start price       = ${start:.2f}")
    print(f"  Price per km      = ${per_km:.2f}")
    print(f"  Price per minute  = ${per_minute:.2f}")
    print("     km   minutes   real price   rule price")
    for km, minutes, price in receipts:
        print(f"  {km:5.1f}   {minutes:7}   {price:10.2f}   {rule_price(position, km, minutes):10.2f}")
    print(f"  Sum of squared errors: {cost(position):.4f}")


# ---------- The PSO formulas ----------
def random_position():
    # Step 0: x = LOWER + rand(0, 1) * (UPPER - LOWER), for every variable
    position = []
    for j in range(D):
        position.append(LOWER[j] + random.random() * (UPPER[j] - LOWER[j]))
    return position


def random_velocity():
    # Step 0: a small random velocity for every variable.
    # It is at most 10 % of the range of that variable.
    velocity = []
    for j in range(D):
        size = 0.1 * (UPPER[j] - LOWER[j])
        velocity.append(random.uniform(-size, size))
    return velocity


def new_velocity(position, velocity, own_best, swarm_best):
    # Step 3: v = W*v + C1*rand1*(p - x) + C2*rand2*(g - x), for every variable
    result = []
    for j in range(D):
        # New random numbers for every variable
        rand1 = random.random()
        rand2 = random.random()
        inertia = W * velocity[j]
        own_pull = C1 * rand1 * (own_best[j] - position[j])
        swarm_pull = C2 * rand2 * (swarm_best[j] - position[j])
        result.append(inertia + own_pull + swarm_pull)
    return result


def new_position(position, velocity):
    # Step 3: x = x + v, for every variable
    result = []
    for j in range(D):
        value = position[j] + velocity[j]
        # If the value is outside its range, put it back on the border
        value = min(max(value, LOWER[j]), UPPER[j])
        result.append(value)
    return result


def best_of(positions):
    # The position with the smallest cost in a list
    best = positions[0]
    for position in positions:
        if cost(position) < cost(best):
            best = position
    return best.copy()


# ---------- The main loop ----------
def run_pso():
    # Step 0: random positions and velocities
    positions = []
    velocities = []
    for _ in range(NUM_PARTICLES):
        positions.append(random_position())
        velocities.append(random_velocity())

    # Each particle remembers its best place. At the start it is where it stands.
    # copy() makes a new list, so the memory does not change when the particle moves.
    own_bests = []
    for position in positions:
        own_bests.append(position.copy())

    for round_number in range(1, MAX_ROUNDS + 1):
        # Step 1: if a particle is in a better place, update its memory
        for i in range(NUM_PARTICLES):
            if cost(positions[i]) < cost(own_bests[i]):
                own_bests[i] = positions[i].copy()

        # Step 2: the best memory of all particles becomes g
        swarm_best = best_of(own_bests)

        # Step 3: new velocity, then new position, for every particle
        for i in range(NUM_PARTICLES):
            velocities[i] = new_velocity(positions[i], velocities[i],
                                         own_bests[i], swarm_best)
            positions[i] = new_position(positions[i], velocities[i])

        # Print every 10 rounds
        if round_number % 10 == 0:
            print(f"Round {round_number:3}: best error = {cost(swarm_best):.4f}")

    # Step 4: we stop after MAX_ROUNDS. The answer is g.
    return swarm_best


# ---------- Try it ----------
# Use the same random numbers on every run.
# Remove this line to see a new run each time.
random.seed(1)

best = run_pso()

print("\nBest rule found:")
decode(best)
print(f"  The smallest possible error is about {BEST_POSSIBLE:.4f}")
