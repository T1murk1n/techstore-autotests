"""Page Object каталога: поиск, категории, сортировка и карточки."""

from playwright.sync_api import Locator

from tests.pages.base_page import BasePage


class CatalogPage(BasePage):
    CATEGORY_TEST_IDS = {
        "all": "filter-all",
        "audio": "filter-audio",
        "computers": "filter-computers",
        "gadgets": "filter-gadgets",
    }

    @property
    def cards(self) -> Locator:
        return self.by_test_id("product-card")

    @property
    def search(self) -> Locator:
        return self.by_test_id("product-search")

    @property
    def sort(self) -> Locator:
        return self.by_test_id("sort-products")

    @property
    def count(self) -> Locator:
        return self.by_test_id("products-count")

    @property
    def empty_state(self) -> Locator:
        return self.by_test_id("empty-state")

    def filter_by(self, category: str) -> None:
        self.by_test_id(self.CATEGORY_TEST_IDS[category]).click()

    def product_card(self, product_id: str) -> Locator:
        return self.page.locator(f'[data-testid="product-card"][data-product-id="{product_id}"]')

    def add_to_cart(self, product_id: str) -> None:
        self.by_test_id(f"add-to-cart-{product_id}").click()

    def open_product_details(self, product_id: str) -> None:
        self.product_card(product_id).get_by_test_id("product-name").click()

    def visible_product_ids(self) -> list[str]:
        return self.cards.evaluate_all("cards => cards.map(card => card.dataset.productId)")
