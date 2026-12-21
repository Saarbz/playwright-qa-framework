from collections.abc import Callable, Iterator

import pytest
from playwright.sync_api import APIRequestContext, Page, Playwright

from api.client import BookingClient
from api.models import Booking, BookingDates
from config.settings import Settings, load_settings
from pages.inventory_page import InventoryPage
from pages.login_page import LoginPage


@pytest.fixture(scope="session")
def settings() -> Settings:
    return load_settings()


@pytest.fixture(scope="session")
def base_url(settings: Settings) -> str:
    return settings.base_url


@pytest.fixture(scope="session", autouse=True)
def use_data_test_attribute(playwright: Playwright) -> None:
    # SauceDemo marks elements with data-test, not Playwright's default data-testid.
    playwright.selectors.set_test_id_attribute("data-test")


@pytest.fixture
def inventory_page(page: Page, settings: Settings) -> InventoryPage:
    login_page = LoginPage(page)
    login_page.open()
    login_page.login(settings.username, settings.password)
    return InventoryPage(page)


@pytest.fixture(scope="session")
def api_request(playwright: Playwright, settings: Settings) -> Iterator[APIRequestContext]:
    context = playwright.request.new_context(
        base_url=settings.api_url,
        extra_http_headers={"Accept": "application/json"},
    )
    yield context
    context.dispose()


@pytest.fixture(scope="session")
def booking_client(api_request: APIRequestContext) -> BookingClient:
    return BookingClient(api_request)


@pytest.fixture(scope="session")
def auth_token(booking_client: BookingClient, settings: Settings) -> str:
    response = booking_client.create_token(settings.api_username, settings.api_password)
    assert response.ok, f"auth failed: {response.status}"
    return response.json()["token"]


def make_booking(**overrides) -> Booking:
    fields = {
        "firstname": "Dana",
        "lastname": "Levi",
        "totalprice": 450,
        "depositpaid": True,
        "bookingdates": BookingDates(checkin="2027-03-01", checkout="2027-03-04"),
        "additionalneeds": "Breakfast",
    }
    return Booking(**{**fields, **overrides})


@pytest.fixture
def created_booking(
    booking_client: BookingClient, auth_token: str
) -> Iterator[Callable[..., tuple[int, Booking]]]:
    """Creates bookings through the API and deletes them after the test,
    so tests never depend on shared data on the public server."""
    created_ids: list[int] = []

    def create(**overrides) -> tuple[int, Booking]:
        booking = make_booking(**overrides)
        response = booking_client.create_booking(booking)
        assert response.ok, f"create booking failed: {response.status}"
        booking_id = response.json()["bookingid"]
        created_ids.append(booking_id)
        return booking_id, booking

    yield create

    for booking_id in created_ids:
        booking_client.delete_booking(booking_id, auth_token)
