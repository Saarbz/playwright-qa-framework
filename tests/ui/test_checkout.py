import pytest
from playwright.sync_api import expect

from pages.cart_page import CartPage
from pages.checkout_page import CheckoutPage
from pages.inventory_page import InventoryPage


def start_checkout(inventory_page: InventoryPage, *items: str) -> CheckoutPage:
    for item in items:
        inventory_page.add_to_cart(item)
    inventory_page.open_cart()
    CartPage(inventory_page.page).checkout()
    return CheckoutPage(inventory_page.page)


@pytest.mark.smoke
@pytest.mark.ui
def test_checkout_completes_with_correct_totals(inventory_page: InventoryPage):
    checkout = start_checkout(inventory_page, "Sauce Labs Backpack", "Sauce Labs Onesie")

    checkout.fill_information("Dana", "Levi", "3657100")

    assert checkout.subtotal() == checkout.item_price_total()
    assert checkout.total() == round(checkout.subtotal() + checkout.tax(), 2)

    checkout.finish()

    expect(checkout.complete_header).to_have_text("Thank you for your order!")


@pytest.mark.regression
@pytest.mark.ui
@pytest.mark.parametrize(
    ("first", "last", "postal", "message"),
    [
        ("", "Levi", "3657100", "First Name is required"),
        ("Dana", "", "3657100", "Last Name is required"),
        ("Dana", "Levi", "", "Postal Code is required"),
    ],
    ids=["missing-first-name", "missing-last-name", "missing-postal-code"],
)
def test_checkout_requires_customer_information(
    inventory_page: InventoryPage, first: str, last: str, postal: str, message: str
):
    checkout = start_checkout(inventory_page, "Sauce Labs Backpack")

    checkout.fill_information(first, last, postal)

    expect(checkout.error).to_contain_text(message)
