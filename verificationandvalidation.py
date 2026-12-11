import simpy
from airport import create_airport_resources, SIMULATION_TIME
from statsairport import SimulationStats

def test_zero_arrivals():

    print("\nTEST 1: ZERO PASSENGER ARRIVALS")

    env = simpy.Environment()
    resources = create_airport_resources(env)
    stats = SimulationStats()

    env.run(until=SIMULATION_TIME)

    results = stats.get_results(SIMULATION_TIME)

    print("\nZERO-ARRIVAL TEST RESULTS")

    for name, value in results.items():
        print(name, ":", value)


def test_deterministic_scenario():

    print("\nTEST 2: DETERMINISTIC EVENT TRACE")

    env = simpy.Environment()

    checkin = simpy.Resource(env, capacity=1)
    security = simpy.Resource(env, capacity=1)

    results = {}
    event_trace = []
    passengers_in_system = 0

    checkin_service = 3
    security_service = 2

    event_trace.append((env.now, "Start", 0, 0))

    def passenger_process(passenger_id, arrival_time):

        nonlocal passengers_in_system

        yield env.timeout(arrival_time)

        passengers_in_system += 1

        request = checkin.request()

        if checkin.count == 0:
            event = passenger_id + " starts check-in"
        else:
            event = passenger_id + " joins queue"

        event_trace.append(
            (env.now, event, passengers_in_system, checkin.count)
        )

        yield request

        checkin_wait = env.now - arrival_time

        yield env.timeout(checkin_service)

        checkin_completion = env.now

        passengers_in_system -= 1
        checkin.release(request)

        event_trace.append(
            (env.now, passenger_id + " completes check-in",
             passengers_in_system, checkin.count)
        )

        security_arrival = env.now

        with security.request() as request:

            yield request

            security_wait = env.now - security_arrival

            yield env.timeout(security_service)

            security_completion = env.now

        results[passenger_id] = {
            "Check-in wait": checkin_wait,
            "Check-in completion": checkin_completion,
            "Security wait": security_wait,
            "Security completion": security_completion
        }

    env.process(passenger_process("Passenger 1", 0))
    env.process(passenger_process("Passenger 2", 1))

    env.run()

    print("\nEVENT TRACE TABLE")
    print(f"{'CLOCK':<12}{'EVENT TYPE':<43}{'Passenger count':<16}{'STATUS'}")
    print("-" * 80)

    for clock, event, count, status in event_trace:
        print(f"{clock:<12}{event:<43}{count:<16}{status}")

    expected_results = {
        "Passenger 1": {
            "Check-in wait": 0,
            "Check-in completion": 3,
            "Security wait": 0,
            "Security completion": 5
        },
        "Passenger 2": {
            "Check-in wait": 2,
            "Check-in completion": 6,
            "Security wait": 0,
            "Security completion": 8
        }
    }

    print("\nDETERMINISTIC TEST RESULTS")

    for passenger in expected_results:

        print("\n", passenger)

        for measure in expected_results[passenger]:

            actual = results[passenger][measure]
            expected = expected_results[passenger][measure]

            print(measure, ":", actual, "(Expected:", expected, ")")


def main():

    print("SMITHS FALLS / MONTAGUE AIRPORT")
    print("VERIFICATION AND VALIDATION")

    test_zero_arrivals()
    test_deterministic_scenario()


if __name__ == "__main__":
    main()
