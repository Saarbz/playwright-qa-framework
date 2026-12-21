from playwright.sync_api import Locator, Page


class InventoryPage:
    def __init__(self, page: Page):
        self.page = page
        self.title = page.get_by_test_id("title")
        self.items = page.get_by_test_id("inventory-item")
        self.item_names = page.get_by_test_id("inventory-item-name")
        self.item_prices = page.get_by_test_id("inventory-item-price")
        self.sort_select = page.get_by_test_id("product-sort-container")
        self.cart_badge = page.get_by_test_id("shopping-cart-badge")
        self.cart_link = page.get_by_test_id("shopping-cart-link")

    def item(self, name: str) -> Locator:
        return self.items.filter(has_text=name)

    def add_to_cart(self, name: str) -> None:
        self.item(name).get_by_role("button", name="Add to cart").click()

    def remove_from_cart(self, name: str) -> None:
        self.item(name).get_by_role("button", name="Remove").click()

    def sort_by(self, option: str) -> None:
        """option is one of: az, za, lohi, hilo."""
        self.sort_select.select_option(option)

    def prices(self) -> list[float]:
        return [float(text.lstrip("$")) for text in self.item_prices.all_inner_texts()]

    def open_cart(self) -> None:
        self.cart_link.click()
