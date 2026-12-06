import simpy
import numpy as np

# Manage flight schedule

# Develops a Flight class for schedules and capacity
class Flight:

    # Initialize the flight's instance attributes
    def __init__(self, destination, departure_time, coach_capacity, business_capacity):
        self.destination = destination
        self.departure_time = departure_time

        # Original Seat Capacity
        self.coach_capacity = coach_capacity
        self.business_capacity = business_capacity

        # Track remaining seating
        self.available_coach_seats = coach_capacity
        self.available_business_seats = business_capacity  # Regional seats are reserved in advance

        # Generate passenger assigned to each flight
        self.coach_passengers = 0
        self.business_passengers = 0


# Boarding Logic - Commuter flights
commuter_queue = []  # Queue for commuter passengers waiting to board


# Board commuter passengers onto an Ottawa flight
def board_commuter_passengers(flight):

    # Determine how many passengers can board
    available_seats = flight.available_coach_seats

    # Select passengers who can board (FIFO)
    boarded_passengers = commuter_queue[:available_seats]

    # Remove boarded passengers from the waiting queue
    del commuter_queue[:len(boarded_passengers)]

    # Update the remaining available seating
    flight.available_coach_seats -= len(boarded_passengers)

    return boarded_passengers


# Create a list containing every scheduled flight
def create_flight_schedule(simulation_time):

    flights = []

    # Commuter flights to Ottawa: every hour on the half hour
    for time in range(30, simulation_time, 60):
        # Define available seats - Commuter 40 coach
        flight = Flight("Ottawa", time, 40, 0)
        flights.append(flight)

    # Provincial flights: every six hours
    for time in range(0, simulation_time, 360):
        # Define available seats - Provincial 140 coach, 40 business
        flight = Flight("Calgary", time, 140, 40)
        flights.append(flight)

    # Sort flights into chronological order
    flights.sort(key=lambda flight: flight.departure_time)

    return flights


# Boarding Logic - Provincial passenger demand
def provincial_demand(flights, rng):

    for flight in flights:

        if flight.destination == "Calgary":

            # Occupied business seats
            flight.business_passengers = rng.binomial(40, 0.75)

            # Occupied coach seats
            flight.coach_passengers = rng.binomial(140, 0.85)

    return flights
