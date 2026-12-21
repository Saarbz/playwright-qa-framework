import pytest
from playwright.sync_api import Page, expect

from config.settings import Settings
from pages.login_page import LoginPage


@pytest.mark.smoke
@pytest.mark.ui
def test_standard_user_can_log_in(page: Page, settings: Settings):
    login_page = LoginPage(page)
    login_page.open()
    login_page.login(settings.username, settings.password)

    expect(page).to_have_url(f"{settings.base_url}/inventory.html")
    expect(page.get_by_test_id("title")).to_have_text("Products")
