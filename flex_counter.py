import simpy
import numpy as np
from scipy.stats import t

from flights import create_flight_schedule, provincial_demand
from passengers import commuter_arrivals, provincial_arrivals
from airport import create_flexible_airport_resources, passenger_process
from statsairport import SimulationStats
from flex_counter import create_flexible_checkin_resources, request_checkin_counter


SIMULATION_DAYS = 7
SIMULATION_TIME = SIMULATION_DAYS * 24 * 60
RANDOM_SEED = 42
NUM_REPLICATIONS = 75


def run_replication(seed):

    rng = np.random.default_rng(seed)
    env = simpy.Environment()
    resources = create_flexible_airport_resources(env)
    stats = SimulationStats()

    flights = create_flight_schedule(SIMULATION_TIME)
    flights = provincial_demand(flights, rng)

    for flight in flights:
        if flight.destination == "Calgary":
            stats.operating_costs += 12000
        else:
            stats.operating_costs += 1500

    stats.staffing_costs = 6 * 35 * (SIMULATION_TIME / 60)

    env.process(commuter_arrivals(
        env, rng, resources, stats, flights, passenger_process))
    env.process(provincial_arrivals(
        env, flights, rng, resources, stats, passenger_process))

    env.run(until=SIMULATION_TIME)

    return stats.get_results(SIMULATION_TIME, 1, 4, 1, 2, 1)


def run_simulation():

    results = []

    for i in range(NUM_REPLICATIONS):
        results.append(run_replication(RANDOM_SEED + i))
        print("Replication", i + 1, "completed")

    final_results = {}

    for name in results[0]:
        values = [r[name] for r in results]
        mean = np.mean(values)
        sd = np.std(values, ddof=1)
        margin = t.ppf(0.975, NUM_REPLICATIONS - 1) * sd / np.sqrt(NUM_REPLICATIONS)

        final_results[name] = {
            "mean": mean,
            "lower_ci": mean - margin,
            "upper_ci": mean + margin
        }

    return final_results


if __name__ == "__main__":

    print("AIRPORT SIMULATION - ALTERNATIVE 2")

    results = run_simulation()

    for name, values in results.items():
        print("\n", name)
        print("Mean:", round(values["mean"], 2))
        print("95% CI:", round(values["lower_ci"], 2),
              "to", round(values["upper_ci"], 2))

    print("\nSimulation completed.")
