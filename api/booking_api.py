# api/booking_api.py
import requests

class BookingAPI:

    BASE_URL = "https://restful-booker.herokuapp.com"

    def __init__(self):
        # session reuses the same connection for every request
        self.session = requests.Session()

        # token starts as None — set once authenticate() is called
        self.token = None

    def ping(self):
        # health check — confirms the API is alive
        # returns 201 Created (yes, that's odd, but that's what this API does)
        return self.session.get(f"{self.BASE_URL}/ping")

    def authenticate(self, username="admin", password="password123"):
        # POST /auth with credentials — returns a token in the response body
        response = self.session.post(
            f"{self.BASE_URL}/auth",
            json={"username": username, "password": password}
        )
        data = response.json()

        # only store the token if the login succeeded
        # "token" key only exists when credentials are correct
        if "token" in data:
            self.token = data["token"]
        return response

    def get_all_booking_ids(self):
        # GET /booking — returns a list of {"bookingid": x} objects
        return self.session.get(f"{self.BASE_URL}/booking")

    def get_booking_by_id(self, booking_id: int):
        # GET /booking/{id} — returns full booking details
        return self.session.get(f"{self.BASE_URL}/booking/{booking_id}")

    def create_booking(self, firstname, lastname, totalprice, depositpaid,
                        checkin, checkout, additionalneeds=""):
        payload = {
            "firstname": firstname,
            "lastname": lastname,
            "totalprice": totalprice,
            "depositpaid": depositpaid,
            "bookingdates": {
                "checkin": checkin,
                "checkout": checkout
            },
            "additionalneeds": additionalneeds
        }
        # creating a booking does NOT require authentication
        # nested dict (bookingdates) is sent as nested JSON automatically
        return self.session.post(f"{self.BASE_URL}/booking", json=payload)

    def update_booking(self, booking_id, firstname, lastname, totalprice,
                        depositpaid, checkin, checkout, additionalneeds=""):
        payload = {
            "firstname": firstname,
            "lastname": lastname,
            "totalprice": totalprice,
            "depositpaid": depositpaid,
            "bookingdates": {
                "checkin": checkin,
                "checkout": checkout
            },
            "additionalneeds": additionalneeds
        }
        # PUT replaces the whole booking — requires the auth token
        # token is sent as a cookie, not a header, for this specific API
        return self.session.put(
            f"{self.BASE_URL}/booking/{booking_id}",
            json=payload,
            cookies={"token": self.token}
        )

    def partial_update_booking(self, booking_id, **kwargs):
        # PATCH updates only the fields passed in kwargs
        # **kwargs collects any named arguments into a dict
        # e.g. partial_update_booking(1, firstname="Jane") -> {"firstname": "Jane"}
        return self.session.patch(
            f"{self.BASE_URL}/booking/{booking_id}",
            json=kwargs,
            cookies={"token": self.token}
        )

    def delete_booking(self, booking_id: int):
        # DELETE also requires the auth token
        return self.session.delete(
            f"{self.BASE_URL}/booking/{booking_id}",
            cookies={"token": self.token}
        )