import numpy as np
from scipy.stats import truncnorm


class Passenger:

    def __init__(self, passenger_type, travel_class, arrival_time, bags, assigned_flight=None):
        self.passenger_type = passenger_type
        self.travel_class = travel_class
        self.arrival_time = arrival_time
        self.bags = bags
        self.assigned_flight = assigned_flight


def generate_bags(passenger_type, rng):

    if passenger_type == "commuter":
        probabilities = [0.70, 0.25, 0.05]
    else:
        probabilities = [0.30, 0.50, 0.20]

    return rng.choice([0, 1, 2], p=probabilities)


def create_passenger(passenger_type, travel_class, arrival_time, rng, assigned_flight=None):

    bags = generate_bags(passenger_type, rng)

    passenger = Passenger(passenger_type, travel_class, arrival_time, bags, assigned_flight)

    return passenger


def commuter_arrivals(env, rng, resources, stats, flights, process_passenger):

    arrival_rate = 40 / 60

    while True:

        time = rng.exponential(1 / arrival_rate)
        yield env.timeout(time)

        passenger = create_passenger("commuter", "coach", env.now, rng)

        env.process(process_passenger(
            env, passenger, resources, stats, rng, flights
        ))


def provincial_arrivals(env, flights, rng, resources, stats, process_passenger):

    mean = 75
    sd = np.sqrt(50)

    minimum = 45
    maximum = 240

    a = (minimum - mean) / sd
    b = (maximum - mean) / sd

    passengers = []

    for flight in flights:

        if flight.destination == "Calgary":

            for travel_class, count in [
                ("business", flight.business_passengers),
                ("coach", flight.coach_passengers)
            ]:

                for i in range(count):

                    lead_time = truncnorm.rvs(
                        a, b, loc=mean, scale=sd, random_state=rng
                    )

                    arrival_time = flight.departure_time - lead_time

                    if arrival_time >= 0:

                        passenger = create_passenger(
                            "provincial", travel_class,
                            arrival_time, rng, flight
                        )

                        passengers.append(passenger)

    passengers.sort(key=lambda p: p.arrival_time)

    for passenger in passengers:

        wait = passenger.arrival_time - env.now
        yield env.timeout(max(0, wait))

        env.process(process_passenger(
            env, passenger, resources, stats, rng, flights
        ))
