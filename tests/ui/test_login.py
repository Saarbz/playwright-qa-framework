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


@pytest.mark.regression
@pytest.mark.ui
@pytest.mark.parametrize(
    ("username", "password", "message"),
    [
        ("locked_out_user", "secret_sauce", "Sorry, this user has been locked out."),
        ("standard_user", "wrong_password", "Username and password do not match"),
        ("", "secret_sauce", "Username is required"),
        ("standard_user", "", "Password is required"),
    ],
    ids=["locked-out", "wrong-password", "missing-username", "missing-password"],
)
def test_login_rejected(page: Page, username: str, password: str, message: str):
    login_page = LoginPage(page)
    login_page.open()
    login_page.login(username, password)

    expect(login_page.error).to_contain_text(message)
    expect(page).not_to_have_url("**/inventory.html")


@pytest.mark.regression
@pytest.mark.ui
def test_inventory_requires_login(page: Page):
    page.goto("/inventory.html")

    expect(LoginPage(page).error).to_contain_text("You can only access '/inventory.html'")
