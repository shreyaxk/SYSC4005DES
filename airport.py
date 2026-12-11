import simpy
SIMULATION_TIME = 7 * 24 * 60

def create_airport_resources(env, business_counters=1, coach_counters=3,business_security_lanes=1, coach_security_lanes=2):
    return (simpy.Resource(env, capacity=business_counters),simpy.Resource(env, capacity=coach_counters),simpy.Resource(env, capacity=business_security_lanes),simpy.Resource(env, capacity=coach_security_lanes))


def create_flexible_airport_resources(env):
    from flex_counter import create_flexible_checkin_resources
    checkin = create_flexible_checkin_resources(env)
  return (checkin["business_checkin"],checkin["coach_checkin"],checkin["flexible_checkin"],simpy.Resource(env, capacity=1),simpy.Resource(env, capacity=2))


def checkin_service_time(rng, bags):
    return rng.exponential(2) + sum(rng.exponential(1) for _ in range(bags)) + rng.exponential(3)


def security_service_time(rng):
    return rng.exponential(3)


def passenger_process(env, passenger, resources, stats, rng, flights):
  business = passenger.travel_class == "business"
  flexible = len(resources) == 5

    if flexible:
        business_checkin, coach_checkin, flex_checkin, business_security, coach_security = resources
        from flex_counter import request_checkin_counter
    else:
        business_checkin, coach_checkin, business_security, coach_security = resources
        flex_checkin = None

    checkin = business_checkin if business else coach_checkin
    security = business_security if business else coach_security

    arrival = env.now

    if flexible:
        stats.checkin_queue_lengths.append(
            len(business_checkin.queue) + len(coach_checkin.queue) + len(flex_checkin.queue)
        )

        checkin, request = yield env.process(request_checkin_counter(
            env, passenger, {
                "business_checkin": business_checkin,
                "coach_checkin": coach_checkin,
                "flexible_checkin": flex_checkin
            }
        ))
    else:
        stats.checkin_queue_lengths.append(len(checkin.queue))
        request = checkin.request()

    yield request

    wait = env.now - arrival
    stats.checkin_waiting_times.append(wait)

    if business:
        stats.business_checkin_waiting_times.append(wait)
    else:
        stats.coach_checkin_waiting_times.append(wait)

    service = min(checkin_service_time(rng, passenger.bags),
                  max(0, SIMULATION_TIME - env.now))

    if flexible and checkin is flex_checkin:
        stats.flexible_checkin_busy_time += service
    elif business:
        stats.business_checkin_busy_time += service
    else:
        stats.coach_checkin_busy_time += service

    yield env.timeout(service)
    checkin.release(request)

    stats.security_queue_lengths.append(len(security.queue))
    arrival = env.now

    with security.request() as request:
        yield request

        wait = env.now - arrival
        stats.security_waiting_times.append(wait)

        if business:
            stats.business_security_waiting_times.append(wait)
        else:
            stats.coach_security_waiting_times.append(wait)

        service = min(security_service_time(rng),
                      max(0, SIMULATION_TIME - env.now))

        if business:
            stats.business_security_busy_time += service
        else:
            stats.coach_security_busy_time += service

        yield env.timeout(service)

    price = 1000 if business else 500

    if passenger.passenger_type == "provincial":
        if env.now <= passenger.assigned_flight.departure_time:
            stats.passengers_boarded += 1
            stats.ticket_revenue += price
        else:
            stats.passengers_missed_flight += 1
            if passenger.assigned_flight.departure_time - passenger.arrival_time >= 90:
                stats.refunds += price

    elif passenger.passenger_type == "commuter":
        for flight in flights:
            if flight.destination == "Ottawa" and flight.departure_time >= env.now:
                if flight.available_coach_seats > 0:
                    flight.available_coach_seats -= 1
                    stats.passengers_boarded += 1
                    stats.ticket_revenue += 200
                    break
        else:
            stats.commuter_passengers_left_behind += 1
