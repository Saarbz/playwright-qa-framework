import pytest

from api.client import BookingClient
from api.models import Booking, BookingDates
from config.settings import Settings

pytestmark = pytest.mark.api


@pytest.mark.smoke
def test_create_and_read_booking(booking_client: BookingClient, created_booking):
    booking_id, booking = created_booking()

    response = booking_client.get_booking(booking_id)

    assert response.status == 200
    assert Booking.from_dict(response.json()) == booking


@pytest.mark.regression
def test_booking_response_contract(booking_client: BookingClient, created_booking):
    booking_id, _ = created_booking()

    body = booking_client.get_booking(booking_id).json()

    expected_types = {
        "firstname": str,
        "lastname": str,
        "totalprice": int,
        "depositpaid": bool,
        "bookingdates": dict,
    }
    for field, expected_type in expected_types.items():
        assert isinstance(body.get(field), expected_type), f"{field}: {body.get(field)!r}"
    assert set(body["bookingdates"]) == {"checkin", "checkout"}


@pytest.mark.regression
def test_filter_bookings_by_name(booking_client: BookingClient, created_booking):
    booking_id, _ = created_booking(firstname="Yarden", lastname="Mizrahi")

    response = booking_client.get_booking_ids(firstname="Yarden", lastname="Mizrahi")

    assert response.status == 200
    assert booking_id in [entry["bookingid"] for entry in response.json()]


@pytest.mark.regression
def test_full_update_booking(booking_client: BookingClient, created_booking, auth_token: str):
    booking_id, booking = created_booking()
    updated = Booking(
        firstname=booking.firstname,
        lastname=booking.lastname,
        totalprice=900,
        depositpaid=False,
        bookingdates=BookingDates(checkin="2027-04-10", checkout="2027-04-12"),
        additionalneeds="Late checkout",
    )

    response = booking_client.update_booking(booking_id, updated, auth_token)

    assert response.status == 200
    assert Booking.from_dict(booking_client.get_booking(booking_id).json()) == updated


@pytest.mark.regression
def test_partial_update_booking(booking_client: BookingClient, created_booking, auth_token: str):
    booking_id, booking = created_booking()

    response = booking_client.partial_update_booking(booking_id, {"totalprice": 123}, auth_token)

    assert response.status == 200
    body = response.json()
    assert body["totalprice"] == 123
    assert body["firstname"] == booking.firstname


@pytest.mark.regression
def test_delete_booking(booking_client: BookingClient, created_booking, auth_token: str):
    booking_id, _ = created_booking()

    response = booking_client.delete_booking(booking_id, auth_token)

    # Restful Booker answers a successful delete with 201, not 200/204.
    assert response.status == 201
    assert booking_client.get_booking(booking_id).status == 404


@pytest.mark.regression
def test_update_without_token_is_forbidden(booking_client: BookingClient, created_booking):
    booking_id, booking = created_booking()

    response = booking_client.update_booking(booking_id, booking, token=None)

    assert response.status == 403


@pytest.mark.regression
def test_auth_with_bad_credentials_returns_no_token(
    booking_client: BookingClient, settings: Settings
):
    response = booking_client.create_token(settings.api_username, "not-the-password")

    # The API reports bad credentials with a 200 and a reason field.
    assert response.status == 200
    assert response.json() == {"reason": "Bad credentials"}
