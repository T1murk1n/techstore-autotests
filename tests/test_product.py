"""Проверки карточки и краткой информации о товаре."""

from playwright.sync_api import expect


def test_product_details_show_name_and_description_in_notification(app):
    app.catalog.open_product_details("soundwave-pro")
    toast = app.page.get_by_test_id("toast")
    expect(toast).to_be_visible()
    expect(toast).to_contain_text("Soundwave Pro")
    expect(toast).to_contain_text("шумоподавлением")


def test_product_details_can_be_opened_from_product_image(app):
    app.catalog.product_card("airbook-14").locator(".product-visual").click()
    expect(app.page.get_by_test_id("toast")).to_contain_text("AirBook 14")
