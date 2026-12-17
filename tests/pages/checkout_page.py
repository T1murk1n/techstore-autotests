"""Page Object формы оформления заказа и подтверждения."""

from playwright.sync_api import Locator

from tests.pages.base_page import BasePage


class CheckoutPage(BasePage):
    @property
    def modal(self) -> Locator:
        return self.by_test_id("checkout-modal")

    @property
    def success_modal(self) -> Locator:
        return self.by_test_id("success-modal")

    @property
    def total(self) -> Locator:
        return self.by_test_id("checkout-total")

    def open(self) -> None:
        self.by_test_id("open-cart").click()
        self.by_test_id("checkout-button").click()

    def fill_form(
        self,
        *,
        name: str = "Анна Иванова",
        email: str = "anna@example.com",
        phone: str = "+7 (999) 123-45-67",
        address: str = "Москва, улица Тестовая, 10",
    ) -> None:
        self.by_test_id("customer-name").fill(name)
        self.by_test_id("customer-email").fill(email)
        self.by_test_id("customer-phone").fill(phone)
        self.by_test_id("customer-address").fill(address)

    def submit(self) -> None:
        self.by_test_id("submit-order").click()
