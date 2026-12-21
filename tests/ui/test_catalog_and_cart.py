import pytest
from playwright.sync_api import expect

from pages.cart_page import CartPage
from pages.inventory_page import InventoryPage

BACKPACK = "Sauce Labs Backpack"
BIKE_LIGHT = "Sauce Labs Bike Light"


@pytest.mark.regression
@pytest.mark.ui
@pytest.mark.parametrize(("option", "descending"), [("lohi", False), ("hilo", True)])
def test_sort_by_price(inventory_page: InventoryPage, option: str, descending: bool):
    inventory_page.sort_by(option)

    prices = inventory_page.prices()
    assert prices == sorted(prices, reverse=descending)


@pytest.mark.smoke
@pytest.mark.ui
def test_added_items_show_in_cart(inventory_page: InventoryPage):
    inventory_page.add_to_cart(BACKPACK)
    inventory_page.add_to_cart(BIKE_LIGHT)
    expect(inventory_page.cart_badge).to_have_text("2")

    inventory_page.open_cart()

    expect(CartPage(inventory_page.page).item_names).to_have_text([BACKPACK, BIKE_LIGHT])


@pytest.mark.regression
@pytest.mark.ui
def test_remove_item_from_cart(inventory_page: InventoryPage):
    inventory_page.add_to_cart(BACKPACK)
    inventory_page.open_cart()
    cart = CartPage(inventory_page.page)

    cart.remove(BACKPACK)

    expect(cart.item_names).to_have_count(0)
    expect(inventory_page.cart_badge).to_be_hidden()
