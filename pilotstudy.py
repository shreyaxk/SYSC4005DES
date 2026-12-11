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
PILOT_REPLICATIONS = 10
PRECISION_TARGET = 0.05
kpis = [
    "Business check-in waiting time",
    "Coach check-in waiting time",
    "Business security waiting time",
    "Coach security waiting time",
    "Passengers missed flight",
    "Business check-in utilization",
    "Coach check-in utilization",
    "Business security utilization",
    "Coach security utilization",
    "Net profit"
]
def run_replication(seed):

    rng = np.random.default_rng(seed)
    env = simpy.Environment()

    resources = create_airport_resources(env)
    stats = SimulationStats()

    flights = create_flight_schedule(SIMULATION_TIME)
    flights = provincial_demand(flights, rng)

    for flight in flights:
        if flight.destination == "Calgary":
            stats.operating_costs += 12000
        elif flight.destination == "Ottawa":
            stats.operating_costs += 1500

    agents = 4
    hours = SIMULATION_TIME / 60
    stats.staffing_costs = agents * 35 * hours

    env.process(commuter_arrivals(
        env, rng, resources, stats, flights, passenger_process
))

    env.process(provincial_arrivals(
        env, flights, rng, resources, stats, passenger_process
    ))

    env.run(until=SIMULATION_TIME)

    return stats.get_results(SIMULATION_TIME)


def run_pilot_study():

    print("AIRPORT PILOT STUDY")
    print("Simulation days:", SIMULATION_DAYS)
    print("Pilot replications:", PILOT_REPLICATIONS)

    results = []

    for i in range(PILOT_REPLICATIONS):
        result = run_replication(RANDOM_SEED + i)
        results.append(result)
        print("Replication", i + 1, "completed")

    required = []

    for key in kpis:

        values = [result[key] for result in results]

        mean = np.mean(values)
        sd = np.std(values, ddof=1)

        t_value = t.ppf(0.975, PILOT_REPLICATIONS - 1)
        half_width = t_value * sd / np.sqrt(PILOT_REPLICATIONS)

        if mean == 0 or not np.isfinite(mean) or not np.isfinite(sd):
            needed = float("inf")
        else:
            needed = max(PILOT_REPLICATIONS, int(np.ceil(
                (t_value * sd / (PRECISION_TARGET * abs(mean))) ** 2
            )))

        required.append(needed)

        print("\n", key)
        print("Mean:", round(mean, 2))
        print("95% confidence interval:",
              round(mean - half_width, 2),
              "to", round(mean + half_width, 2))
        print("Half-width:", round(half_width, 2))

        if np.isfinite(needed):
            print("Required replications:", needed)
        else:
            print("Required replications: Undefined")

    final_required = max(required)

    print("\nPILOT STUDY CONCLUSION")
    print("Precision target:", PRECISION_TARGET * 100, "%")
    print("Required replications:", final_required)


if __name__ == "__main__":
    run_pilot_study()
