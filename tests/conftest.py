import pytest
from playwright.sync_api import Playwright

from config.settings import Settings, load_settings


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
