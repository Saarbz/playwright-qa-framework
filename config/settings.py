import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    base_url: str
    api_url: str
    username: str
    password: str


def load_settings() -> Settings:
    # SauceDemo publishes its demo password on the login page, so a default is fine here.
    return Settings(
        base_url=os.getenv("BASE_URL", "https://www.saucedemo.com"),
        api_url=os.getenv("API_URL", "https://restful-booker.herokuapp.com"),
        username=os.getenv("SAUCE_USERNAME", "standard_user"),
        password=os.getenv("SAUCE_PASSWORD") or "secret_sauce",
    )
