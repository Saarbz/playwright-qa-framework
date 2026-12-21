import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    base_url: str
    api_url: str
    username: str
    password: str
    api_username: str
    api_password: str


def load_settings() -> Settings:
    # Both demo apps publish their credentials, so defaults are fine here.
    # Real environments pass them through env vars / CI secrets.
    return Settings(
        base_url=os.getenv("BASE_URL", "https://www.saucedemo.com"),
        api_url=os.getenv("API_URL", "https://restful-booker.herokuapp.com"),
        username=os.getenv("SAUCE_USERNAME", "standard_user"),
        password=os.getenv("SAUCE_PASSWORD") or "secret_sauce",
        api_username=os.getenv("API_USERNAME", "admin"),
        api_password=os.getenv("API_PASSWORD") or "password123",
    )
