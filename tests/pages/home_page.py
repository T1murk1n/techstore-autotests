"""Page Object главной страницы TechStore."""

from playwright.sync_api import Locator, expect

from tests.pages.base_page import BasePage


class HomePage(BasePage):
    @property
    def logo(self) -> Locator:
        return self.by_test_id("brand-logo")

    @property
    def hero_catalog_link(self) -> Locator:
        return self.by_test_id("hero-catalog-link")

    @property
    def benefits(self) -> Locator:
        return self.page.locator("#benefits")

    @property
    def catalog_section(self) -> Locator:
        return self.page.locator("#catalog")

    def assert_loaded(self) -> None:
        expect(self.page).to_have_title("TechStore — техника с умом")
        expect(self.logo).to_be_visible()
