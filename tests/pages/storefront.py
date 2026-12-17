"""Фасад над Page Objects интернет-магазина."""

from playwright.sync_api import Page

from tests.pages.cart_page import CartPage
from tests.pages.catalog_page import CatalogPage
from tests.pages.checkout_page import CheckoutPage
from tests.pages.home_page import HomePage


class Storefront:
    def __init__(self, page: Page) -> None:
        self.page = page
        self.home = HomePage(page)
        self.catalog = CatalogPage(page)
        self.cart = CartPage(page)
        self.checkout = CheckoutPage(page)
        self.browser_errors: list[str] = []
