import re

from playwright.sync_api import Page


def _amount(text: str) -> float:
    return float(re.search(r"\$([\d.]+)", text).group(1))


class CheckoutPage:
    """Covers the three checkout steps: your information, overview and complete."""

    def __init__(self, page: Page):
        self.page = page
        self.first_name = page.get_by_test_id("firstName")
        self.last_name = page.get_by_test_id("lastName")
        self.postal_code = page.get_by_test_id("postalCode")
        self.continue_button = page.get_by_test_id("continue")
        self.error = page.get_by_test_id("error")
        self.item_prices = page.get_by_test_id("inventory-item-price")
        self.subtotal_label = page.get_by_test_id("subtotal-label")
        self.tax_label = page.get_by_test_id("tax-label")
        self.total_label = page.get_by_test_id("total-label")
        self.finish_button = page.get_by_test_id("finish")
        self.complete_header = page.get_by_test_id("complete-header")

    def fill_information(self, first_name: str, last_name: str, postal_code: str) -> None:
        self.first_name.fill(first_name)
        self.last_name.fill(last_name)
        self.postal_code.fill(postal_code)
        self.continue_button.click()

    def item_price_total(self) -> float:
        return round(sum(_amount(t) for t in self.item_prices.all_inner_texts()), 2)

    def subtotal(self) -> float:
        return _amount(self.subtotal_label.inner_text())

    def tax(self) -> float:
        return _amount(self.tax_label.inner_text())

    def total(self) -> float:
        return _amount(self.total_label.inner_text())

    def finish(self) -> None:
        self.finish_button.click()
