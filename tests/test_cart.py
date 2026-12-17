"""Функциональные и граничные проверки корзины."""

import json
import re

import pytest
from playwright.sync_api import expect


@pytest.mark.smoke
@pytest.mark.regression
def test_cart_drawer_opens_and_shows_empty_state(app):
    app.cart.open()
    expect(app.cart.empty_state).to_be_visible()
    expect(app.cart.items).to_have_count(0)
    expect(app.cart.count).to_have_text("0")


def test_add_product_updates_cart_badge(app):
    app.catalog.add_to_cart("soundpods-air")
    expect(app.cart.count).to_have_text("1")


def test_added_product_is_visible_in_cart(app):
    app.catalog.add_to_cart("soundpods-air")
    app.cart.open()
    expect(app.cart.item("soundpods-air")).to_be_visible()
    expect(app.cart.item("soundpods-air")).to_contain_text("SoundPods Air")


def test_adding_same_product_twice_increases_quantity(app):
    app.catalog.add_to_cart("soundpods-air")
    app.catalog.add_to_cart("soundpods-air")
    app.cart.open()
    expect(app.cart.quantity("soundpods-air")).to_have_text("2")
    expect(app.cart.count).to_have_text("2")


def test_cart_can_contain_different_products(app):
    app.catalog.add_to_cart("soundpods-air")
    app.catalog.add_to_cart("soundwave-pro")
    app.cart.open()
    expect(app.cart.items).to_have_count(2)


def test_cart_subtotal_is_sum_of_product_prices(app):
    app.catalog.add_to_cart("soundpods-air")  # 4 990 ₽
    app.catalog.add_to_cart("soundwave-pro")  # 12 990 ₽
    app.cart.open()
    expect(app.cart.subtotal).to_have_text(re.compile(r"17\s980 ₽"))


def test_increasing_quantity_recalculates_total_and_shipping(app):
    app.catalog.add_to_cart("soundpods-air")
    app.cart.open()
    app.cart.increase("soundpods-air")

    expect(app.cart.quantity("soundpods-air")).to_have_text("2")
    expect(app.cart.subtotal).to_have_text(re.compile(r"9\s980 ₽"))
    expect(app.cart.shipping).to_have_text("490 ₽")
    expect(app.cart.total).to_have_text(re.compile(r"10\s470 ₽"))


def test_decreasing_quantity_updates_total(app):
    app.catalog.add_to_cart("soundpods-air")
    app.catalog.add_to_cart("soundpods-air")
    app.cart.open()
    app.cart.decrease("soundpods-air")

    expect(app.cart.quantity("soundpods-air")).to_have_text("1")
    expect(app.cart.subtotal).to_have_text(re.compile(r"4\s990 ₽"))


def test_decreasing_quantity_from_one_removes_product(app):
    app.catalog.add_to_cart("soundpods-air")
    app.cart.open()
    app.cart.decrease("soundpods-air")

    expect(app.cart.items).to_have_count(0)
    expect(app.cart.empty_state).to_be_visible()
    expect(app.cart.count).to_have_text("0")


def test_remove_button_deletes_selected_product(app):
    app.catalog.add_to_cart("soundpods-air")
    app.catalog.add_to_cart("soundwave-pro")
    app.cart.open()
    app.cart.remove("soundpods-air")

    expect(app.cart.items).to_have_count(1)
    expect(app.cart.item("soundwave-pro")).to_be_visible()
    expect(app.cart.item("soundpods-air")).to_have_count(0)


def test_removing_last_product_shows_empty_state(app):
    app.catalog.add_to_cart("soundpods-air")
    app.cart.open()
    app.cart.remove("soundpods-air")

    expect(app.cart.empty_state).to_be_visible()
    expect(app.cart.items).to_have_count(0)


def test_cart_is_preserved_after_page_reload(app):
    app.catalog.add_to_cart("soundpods-air")
    app.catalog.add_to_cart("soundwave-pro")
    app.page.reload(wait_until="domcontentloaded")

    expect(app.cart.count).to_have_text("2")
    app.cart.open()
    expect(app.cart.items).to_have_count(2)


def test_corrupted_local_storage_does_not_break_the_store(app):
    app.page.evaluate("localStorage.setItem('techstore-cart', '{broken-json')")
    app.page.reload(wait_until="domcontentloaded")

    expect(app.cart.count).to_have_text("0")
    app.cart.open()
    expect(app.cart.empty_state).to_be_visible()


def test_unknown_products_in_saved_cart_are_ignored(app):
    invalid_cart = json.dumps(
        [
            {"id": "removed-product", "quantity": 4},
            {"id": "soundpods-air", "quantity": 2},
        ]
    )
    app.page.evaluate("value => localStorage.setItem('techstore-cart', value)", invalid_cart)
    app.page.reload(wait_until="domcontentloaded")

    expect(app.cart.count).to_have_text("2")
    app.cart.open()
    expect(app.cart.items).to_have_count(1)
    expect(app.cart.item("soundpods-air")).to_be_visible()


def test_cart_quantity_is_limited_to_ninety_nine(app):
    app.catalog.add_to_cart("soundpods-air")
    app.page.evaluate("window.TechStoreCart.setQuantity('soundpods-air', 150)")
    app.cart.open()

    expect(app.cart.quantity("soundpods-air")).to_have_text("99")
    expect(app.cart.count).to_have_text("99")


def test_increment_does_not_exceed_quantity_limit(app):
    app.catalog.add_to_cart("soundpods-air")
    app.page.evaluate("window.TechStoreCart.setQuantity('soundpods-air', 99)")
    app.cart.open()
    app.cart.increase("soundpods-air")

    expect(app.cart.quantity("soundpods-air")).to_have_text("99")


def test_cart_can_be_closed_with_close_button(app):
    app.cart.open()
    app.cart.close()
    expect(app.cart.drawer).to_have_attribute("aria-hidden", "true")


def test_cart_backdrop_closes_drawer(app):
    app.cart.open()
    app.page.get_by_test_id("drawer-backdrop").click()
    expect(app.cart.drawer).to_have_attribute("aria-hidden", "true")
