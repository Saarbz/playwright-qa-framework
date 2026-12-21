from playwright.sync_api import APIRequestContext, APIResponse

from api.models import Booking


class BookingClient:
    """Thin wrapper over the Restful Booker endpoints. Returns raw responses so
    tests can assert on status codes, including the error paths."""

    def __init__(self, request: APIRequestContext):
        self.request = request

    def create_token(self, username: str, password: str) -> APIResponse:
        return self.request.post("/auth", data={"username": username, "password": password})

    def create_booking(self, booking: Booking) -> APIResponse:
        return self.request.post("/booking", data=booking.to_dict())

    def get_booking(self, booking_id: int) -> APIResponse:
        return self.request.get(f"/booking/{booking_id}")

    def get_booking_ids(self, **filters: str) -> APIResponse:
        return self.request.get("/booking", params=filters)

    def update_booking(self, booking_id: int, booking: Booking, token: str | None) -> APIResponse:
        return self.request.put(
            f"/booking/{booking_id}", data=booking.to_dict(), headers=self._auth(token)
        )

    def partial_update_booking(self, booking_id: int, fields: dict, token: str) -> APIResponse:
        return self.request.patch(f"/booking/{booking_id}", data=fields, headers=self._auth(token))

    def delete_booking(self, booking_id: int, token: str | None) -> APIResponse:
        return self.request.delete(f"/booking/{booking_id}", headers=self._auth(token))

    @staticmethod
    def _auth(token: str | None) -> dict:
        return {"Cookie": f"token={token}"} if token else {}
