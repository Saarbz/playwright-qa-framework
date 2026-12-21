from playwright.sync_api import Page


class CartPage:
    def __init__(self, page: Page):
        self.page = page
        self.item_names = page.get_by_test_id("inventory-item-name")
        self.checkout_button = page.get_by_test_id("checkout")
        self.continue_shopping_button = page.get_by_test_id("continue-shopping")

    def remove(self, name: str) -> None:
        item = self.page.get_by_test_id("inventory-item").filter(has_text=name)
        item.get_by_role("button", name="Remove").click()

    def checkout(self) -> None:
        self.checkout_button.click()
