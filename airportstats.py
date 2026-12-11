
class SimulationStats:

    def __init__(self):

        self.checkin_waiting_times = []
        self.security_waiting_times = []
        self.business_checkin_waiting_times = []
        self.coach_checkin_waiting_times = []
        self.business_security_waiting_times = []
        self.coach_security_waiting_times = []

        self.checkin_queue_lengths = []
        self.security_queue_lengths = []

        self.passengers_boarded = 0
        self.passengers_missed_flight = 0
        self.commuter_passengers_left_behind = 0

        self.ticket_revenue = 0
        self.operating_costs = 0
        self.staffing_costs = 0
        self.refunds = 0

        self.business_checkin_busy_time = 0
        self.coach_checkin_busy_time = 0
        self.flexible_checkin_busy_time = 0
        self.business_security_busy_time = 0
        self.coach_security_busy_time = 0

    def average(self, values):
        if len(values) == 0:
            return 0
        return sum(values) / len(values)

    def utilization(self, busy_time, counters, simulation_time):
        if counters == 0:
            return 0
        return busy_time / (counters * simulation_time)

    def net_profit(self):
        return self.ticket_revenue - self.operating_costs - self.staffing_costs - self.refunds

    def get_results(self, simulation_time, business_counters=1,
                    coach_counters=3, business_security_lanes=1,
                    coach_security_lanes=2, flexible_checkin_counters=0):

        results = {
            "Average check-in waiting time": self.average(self.checkin_waiting_times),
            "Average security waiting time": self.average(self.security_waiting_times),
            "Business check-in waiting time": self.average(self.business_checkin_waiting_times),
            "Coach check-in waiting time": self.average(self.coach_checkin_waiting_times),
            "Business security waiting time": self.average(self.business_security_waiting_times),
            "Coach security waiting time": self.average(self.coach_security_waiting_times),

            "Average check-in queue": self.average(self.checkin_queue_lengths),
            "Average security queue": self.average(self.security_queue_lengths),
            "Maximum check-in queue": max(self.checkin_queue_lengths, default=0),
            "Maximum security queue": max(self.security_queue_lengths, default=0),

            "Passengers boarded": self.passengers_boarded,
            "Passengers missed flight": self.passengers_missed_flight,
            "Commuters left behind": self.commuter_passengers_left_behind,

            "Ticket revenue": self.ticket_revenue,
            "Operating costs": self.operating_costs,
            "Staffing costs": self.staffing_costs,
            "Refunds": self.refunds,
            "Net profit": self.net_profit(),

            "Business check-in utilization": self.utilization(
                self.business_checkin_busy_time, business_counters, simulation_time),
            "Coach check-in utilization": self.utilization(
                self.coach_checkin_busy_time, coach_counters, simulation_time),
            "Business security utilization": self.utilization(
                self.business_security_busy_time, business_security_lanes, simulation_time),
            "Coach security utilization": self.utilization(
                self.coach_security_busy_time, coach_security_lanes, simulation_time)
        }

        if flexible_checkin_counters > 0:
            results["Flexible check-in utilization"] = self.utilization(
                self.flexible_checkin_busy_time,
                flexible_checkin_counters,
                simulation_time)

        return results
