from dataclasses import asdict, dataclass


@dataclass
class BookingDates:
    checkin: str
    checkout: str


@dataclass
class Booking:
    firstname: str
    lastname: str
    totalprice: int
    depositpaid: bool
    bookingdates: BookingDates
    additionalneeds: str = ""

    def to_dict(self) -> dict:
        return asdict(self)

    @classmethod
    def from_dict(cls, data: dict) -> "Booking":
        return cls(**{**data, "bookingdates": BookingDates(**data["bookingdates"])})
