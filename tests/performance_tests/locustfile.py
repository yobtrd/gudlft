import random

from locust import HttpUser, between, task

WEIGHT_ENDPOINT = 4
WEIGHT_FLOW = 2
WEIGHT_STRESS = 1


class EndpointUser(HttpUser):
    weight = WEIGHT_ENDPOINT
    wait_time = between(1, 3)

    @task
    def show_summary(self):
        self.client.post(
            "/show_summary",
            name="show_summary (endpoint)",
            data={"email": "validemail@valid.com"},
        )

    @task
    def book(self):
        self.client.get(
            "/book/25_places_competition/15_points_club",
            name="book (endpoint)",
        )

    @task
    def purchase_places_stress(self):
        self.client.post(
            "/purchase_places",
            name="purchase_places (endpoint)",
            data={
                "club": "15_points_club",
                "competition": "25_places_competition",
                "places": 5,
            },
        )


class FlowUser(HttpUser):
    weight = WEIGHT_FLOW
    wait_time = between(1, 3)

    def on_start(self):
        self.email = "validemail@valid.com"
        self.club = "13_points_club"
        self.competitions = ["18_places_competition", "5_places_competition"]

    @task
    def user_flow(self):
        self.client.get("/")

        self.client.post(
            "/show_summary", name="show_summary (flow)", data={"email": self.email}
        )

        competition = random.choice(self.competitions)

        self.client.get(
            f"/book/{competition}/{self.club}",
            name="book (flow)",
        )

        self.client.post(
            "/purchase_places",
            name="purchase_places (flow)",
            data={
                "club": self.club,
                "competition": competition,
                "places": random.randint(2, 5),
            },
        )

        self.client.get("/logout")


class StressUser(HttpUser):
    weight = WEIGHT_STRESS
    wait_time = between(0, 1)

    @task
    def purchase_places_perf(self):
        self.client.post(
            "/purchase_places",
            name="purchase_places (stress)",
            data={
                "club": "999_points_club",
                "competition": "999_places_competition",
                "places": random.randint(6, 12),
            },
        )
