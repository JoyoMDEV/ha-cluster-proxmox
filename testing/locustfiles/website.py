import random
import string
from locust import HttpUser, task, between

def random_string(min_len=3, max_len=20):
    length = random.randint(min_len, max_len)
    return "".join(random.choices(string.ascii_letters + string.digits, k=length))


def random_email():
    return f"{random_string(5,10)}@{random_string(3,8)}.com"


def random_customer_payload():
    payload = {}

    if random.choice([True, False]):
        payload["name"] = random_string()

    if random.choice([True, False]):
        payload["email"] = random_email()

    if random.choice([True, False]):
        payload["age"] = random.choice([
            random.randint(-10, 150),
            str(random.randint(1, 99)),
            None
        ])

    if random.choice([True, False]):
        payload["active"] = random.choice([True, False, "yes", 1])

    if random.choice([True, False]):
        payload["metadata"] = {
            "note": random_string(5, 50),
            "randomNumber": random.random()
        }

    if random.choice([True, False]):
        payload[random_string(3, 8)] = random_string(5, 20)

    return payload


class WebUser(HttpUser):
    wait_time = between(2, 6)

    @task(4)
    def index(self):
        self.client.get("/")

    @task(1)
    def customers(self):
        self.client.get("/customers")

    @task(2)
    def inbox(self):
        self.client.get("/inbox")

    @task(3)
    def members(self):
        self.client.get("/settings/members")

    @task(3)
    def notifications(self):
        self.client.get("/settings/notifications")

    @task(3)
    def security(self):
        self.client.get("/settings/security")

    @task(3)
    def create_customer_random(self):
        payload = random_customer_payload()

        with self.client.post(
            "/api/customers",
            json=payload,
            catch_response=True
        ) as response:
            if response.status_code != 200:
                response.failure(
                    f"Unexpected status {response.status_code}, payload={payload}"
                )
            else:
                response.success()