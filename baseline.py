# Baseline Simulation: 1 Business + 3 Coach Counters

import simpy
import numpy as np
from scipy.stats import t
from flights import create_flight_schedule, provincial_demand
from passengers import commuter_arrivals, provincial_arrivals
from airport import create_airport_resources, passenger_process
from statsairport import SimulationStats

SIMULATION_DAYS = 7
SIMULATION_TIME = SIMULATION_DAYS * 24 * 60
RANDOM_SEED = 42
NUM_REPLICATIONS = 75
BUSINESS_COUNTERS, COACH_COUNTERS = 1, 3
BUSINESS_SECURITY_LANES, COACH_SECURITY_LANES = 1, 2

def run_replication(seed):
    rng = np.random.default_rng(seed)
    env = simpy.Environment()
    resources = create_airport_resources(env, BUSINESS_COUNTERS, COACH_COUNTERS,BUSINESS_SECURITY_LANES, COACH_SECURITY_LANES)
    stats = SimulationStats()

    flights = provincial_demand(
        create_flight_schedule(SIMULATION_TIME), rng
    )

    stats.operating_costs = sum(
        12000 if f.destination == "Calgary" else 1500
        for f in flights
    )

    stats.staffing_costs = (
        (BUSINESS_COUNTERS + COACH_COUNTERS) * 35
        * (SIMULATION_TIME / 60)
    )

    env.process(commuter_arrivals(
        env, rng, resources, stats, flights, passenger_process
    ))
    env.process(provincial_arrivals(
        env, flights, rng, resources, stats, passenger_process
    ))

    env.run(until=SIMULATION_TIME)

    return stats.get_results(
        SIMULATION_TIME, BUSINESS_COUNTERS, COACH_COUNTERS,
        BUSINESS_SECURITY_LANES, COACH_SECURITY_LANES
    )


def run_simulation():
    replications = [
        run_replication(RANDOM_SEED + i)
        for i in range(NUM_REPLICATIONS)
    ]

    results = {}

    for name in replications[0]:
        values = np.array([r[name] for r in replications])
        mean = np.mean(values)
        margin = t.ppf(0.975, NUM_REPLICATIONS - 1) * (
            np.std(values, ddof=1) / np.sqrt(NUM_REPLICATIONS)
        )

        results[name] = {
            "mean": mean,
            "lower_ci": mean - margin,
            "upper_ci": mean + margin
        }

    return results


if __name__ == "__main__":
    print("SFMA Airport Simulation - BASELINE")
    print(f"Duration: {SIMULATION_DAYS} days | Replications: {NUM_REPLICATIONS}")

    for name, values in run_simulation().items():
        print(f"\n{name}")
        print(f"Mean: {values['mean']:.2f}")
        print(f"95% CI: ({values['lower_ci']:.2f}, {values['upper_ci']:.2f})")

    print("\nBaseline simulation completed.")
