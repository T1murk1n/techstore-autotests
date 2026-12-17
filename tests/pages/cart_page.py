"""Page Object боковой панели корзины."""

from playwright.sync_api import Locator, expect

from tests.pages.base_page import BasePage


class CartPage(BasePage):
    @property
    def drawer(self) -> Locator:
        return self.by_test_id("cart-drawer")

    @property
    def count(self) -> Locator:
        return self.by_test_id("cart-count")

    @property
    def items(self) -> Locator:
        return self.by_test_id("cart-item")

    @property
    def empty_state(self) -> Locator:
        return self.by_test_id("cart-empty")

    @property
    def subtotal(self) -> Locator:
        return self.by_test_id("cart-subtotal")

    @property
    def shipping(self) -> Locator:
        return self.by_test_id("cart-shipping")

    @property
    def total(self) -> Locator:
        return self.by_test_id("cart-total")

    def open(self) -> None:
        self.by_test_id("open-cart").click()
        expect(self.drawer).to_be_visible()

    def close(self) -> None:
        self.by_test_id("close-cart").click()
        expect(self.drawer).to_have_attribute("aria-hidden", "true")

    def item(self, product_id: str) -> Locator:
        return self.page.locator(f'[data-testid="cart-item"][data-product-id="{product_id}"]')

    def quantity(self, product_id: str) -> Locator:
        return self.item(product_id).get_by_test_id("item-quantity")

    def increase(self, product_id: str) -> None:
        self.item(product_id).get_by_role("button", name="Увеличить количество").click()

    def decrease(self, product_id: str) -> None:
        self.item(product_id).get_by_role("button", name="Уменьшить количество").click()

    def remove(self, product_id: str) -> None:
        self.item(product_id).get_by_role("button", name=f"Удалить {self.product_name(product_id)}").click()

    def product_name(self, product_id: str) -> str:
        return self.item(product_id).locator(".cart-item-info > b").inner_text()
