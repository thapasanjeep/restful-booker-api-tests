# tests/conftest.py
import pytest
from api.booking_api import BookingAPI

@pytest.fixture()
def booking_api():
    # create a fresh BookingAPI object for each test
    api = BookingAPI()

    # authenticate immediately so every test has a valid token ready to use
    # tests that don't need auth (like GET requests) simply won't use self.token
    api.authenticate()

    return api


@pytest.fixture()
def created_booking(booking_api: BookingAPI):
    # this fixture creates a booking BEFORE the test runs,
    # gives the test the booking_id to use,
    # then deletes it AFTER the test finishes — cleanup

    response = booking_api.create_booking(
        firstname="Test",
        lastname="User",
        totalprice=100,
        depositpaid=True,
        checkin="2026-01-01",
        checkout="2026-01-05"
    )
    booking_id = response.json()["bookingid"]

    # yield pauses here, gives booking_id to the test
    yield booking_id

    # after the test finishes (pass or fail), this runs:
    booking_api.delete_booking(booking_id)
    # cleans up — doesn't leave test data behind on the server