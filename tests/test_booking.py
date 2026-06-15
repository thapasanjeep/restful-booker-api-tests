# tests/test_booking.py
import pytest
from api.booking_api import BookingAPI

# ── health check ─────────────────────────────────────────────────────────────

def test_ping(booking_api: BookingAPI):
    response = booking_api.ping()
    # this API returns 201 for ping, not 200 — unusual but documented behaviour
    assert response.status_code == 201


# ── authentication ───────────────────────────────────────────────────────────

def test_authenticate_returns_token(booking_api: BookingAPI):
    # booking_api fixture already called authenticate() in conftest
    # so booking_api.token should already be set
    assert booking_api.token is not None
    assert isinstance(booking_api.token, str)
    assert len(booking_api.token) > 0


def test_authenticate_with_wrong_credentials():
    # create a fresh API object — don't use the fixture
    # because we want to test BAD credentials, not the default good ones
    api = BookingAPI()
    response = api.authenticate(username="wrong", password="wrong")

    data = response.json()
    # this API returns 200 even for bad credentials —
    # but the body contains a "reason" field instead of "token"
    assert "reason" in data
    assert data["reason"] == "Bad credentials"


# ── GET tests ─────────────────────────────────────────────────────────────────

def test_get_all_booking_ids(booking_api: BookingAPI):
    response = booking_api.get_all_booking_ids()
    assert response.status_code == 200

    data = response.json()
    assert isinstance(data, list)
    assert len(data) > 0
    # confirm each item has the expected shape
    assert "bookingid" in data[0]


def test_get_booking_by_id(booking_api: BookingAPI, created_booking):
    # created_booking fixture creates a booking and gives us its id
    response = booking_api.get_booking_by_id(created_booking)
    assert response.status_code == 200

    data = response.json()
    assert data["firstname"] == "Test"
    assert data["lastname"] == "User"
    assert data["bookingdates"]["checkin"] == "2026-01-01"


def test_get_booking_not_found(booking_api: BookingAPI):
    response = booking_api.get_booking_by_id(999999999)
    assert response.status_code == 404


# ── POST — create booking ───────────────────────────────────────────────────

def test_create_booking(booking_api: BookingAPI):
    response = booking_api.create_booking(
        firstname="John",
        lastname="Smith",
        totalprice=150,
        depositpaid=True,
        checkin="2026-03-01",
        checkout="2026-03-10",
        additionalneeds="Breakfast"
    )

    assert response.status_code == 200
    # this API returns 200 (not 201) on successful creation

    data = response.json()
    assert "bookingid" in data
    assert data["booking"]["firstname"] == "John"
    assert data["booking"]["totalprice"] == 150
    assert data["booking"]["bookingdates"]["checkin"] == "2026-03-01"

    # cleanup — delete the booking we just created
    booking_api.delete_booking(data["bookingid"])


# ── PUT — full update ────────────────────────────────────────────────────────

def test_update_booking(booking_api: BookingAPI, created_booking):
    response = booking_api.update_booking(
        booking_id=created_booking,
        firstname="Updated",
        lastname="Name",
        totalprice=200,
        depositpaid=False,
        checkin="2026-02-01",
        checkout="2026-02-10",
        additionalneeds="Late checkout"
    )

    assert response.status_code == 200

    data = response.json()
    assert data["firstname"] == "Updated"
    assert data["totalprice"] == 200
    assert data["depositpaid"] is False


def test_update_booking_without_auth(booking_api: BookingAPI, created_booking):
    # create a SECOND api object that hasn't authenticated
    unauthenticated_api = BookingAPI()

    response = unauthenticated_api.update_booking(
        booking_id=created_booking,
        firstname="Should",
        lastname="Fail",
        totalprice=100,
        depositpaid=True,
        checkin="2026-01-01",
        checkout="2026-01-05"
    )

    # no token = 403 Forbidden
    assert response.status_code == 403


# ── PATCH — partial update ──────────────────────────────────────────────────

def test_partial_update_booking(booking_api: BookingAPI, created_booking):
    response = booking_api.partial_update_booking(
        booking_id=created_booking,
        firstname="OnlyFirstName"
    )

    assert response.status_code == 200

    data = response.json()
    assert data["firstname"] == "OnlyFirstName"
    # lastname should remain unchanged from the original "User"
    assert data["lastname"] == "User"


# ── DELETE ────────────────────────────────────────────────────────────────────

def test_delete_booking(booking_api: BookingAPI):
    # create a booking specifically to delete — don't use created_booking
    # because that fixture ALSO tries to delete at teardown
    create_response = booking_api.create_booking(
        firstname="ToDelete",
        lastname="Booking",
        totalprice=50,
        depositpaid=True,
        checkin="2026-04-01",
        checkout="2026-04-05"
    )
    booking_id = create_response.json()["bookingid"]

    delete_response = booking_api.delete_booking(booking_id)
    assert delete_response.status_code == 201
    # this API returns 201 for successful delete — also unusual

    # confirm it's actually gone
    get_response = booking_api.get_booking_by_id(booking_id)
    assert get_response.status_code == 404