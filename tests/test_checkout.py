"""Позитивные, негативные и граничные сценарии оформления заказа."""

import re

import pytest
from playwright.sync_api import expect


@pytest.mark.smoke
@pytest.mark.regression
def test_checkout_modal_opens_when_cart_contains_a_product(app):
    app.catalog.add_to_cart("soundpods-air")
    app.checkout.open()
    expect(app.checkout.modal).to_be_visible()


def test_checkout_button_is_unavailable_for_empty_cart(app):
    app.cart.open()
    expect(app.page.get_by_test_id("checkout-button")).to_be_hidden()
    expect(app.checkout.modal).to_be_hidden()


def test_checkout_total_includes_paid_shipping_below_threshold(app):
    app.catalog.add_to_cart("soundpods-air")  # 4 990 ₽ + 490 ₽ доставка
    app.checkout.open()
    expect(app.checkout.total).to_have_text(re.compile(r"5\s480 ₽"))


def test_checkout_total_has_free_shipping_from_ten_thousand(app):
    app.catalog.add_to_cart("soundwave-pro")  # 12 990 ₽, бесплатная доставка
    app.checkout.open()
    expect(app.checkout.total).to_have_text(re.compile(r"12\s990 ₽"))


def test_empty_checkout_form_shows_validation_errors_for_all_fields(app):
    app.catalog.add_to_cart("soundpods-air")
    app.checkout.open()
    app.checkout.submit()

    for field in ("name", "email", "phone", "address"):
        error = app.page.locator(f'[data-error-for="{field}"]')
        expect(error).not_to_be_empty()
        expect(app.page.get_by_test_id(f"customer-{field}")).to_have_attribute("aria-invalid", "true")
    expect(app.checkout.success_modal).to_be_hidden()


@pytest.mark.parametrize(
    ("field", "invalid_value"),
    [
        ("name", "A"),
        ("email", "not-an-email"),
        ("phone", "12345"),
        ("address", "Дом"),
    ],
)
def test_invalid_customer_field_prevents_order_submission(app, field, invalid_value):
    app.catalog.add_to_cart("soundpods-air")
    app.checkout.open()
    values = {
        "name": "Анна Иванова",
        "email": "anna@example.com",
        "phone": "+7 (999) 123-45-67",
        "address": "Москва, улица Тестовая, 10",
    }
    values[field] = invalid_value
    app.checkout.fill_form(**values)
    app.checkout.submit()

    expect(app.page.locator(f'[data-error-for="{field}"]')).not_to_be_empty()
    expect(app.page.get_by_test_id(f"customer-{field}")).to_have_attribute("aria-invalid", "true")
    expect(app.checkout.success_modal).to_be_hidden()
    expect(app.cart.count).to_have_text("1")


def test_field_error_disappears_after_user_corrects_value(app):
    app.catalog.add_to_cart("soundpods-air")
    app.checkout.open()
    app.checkout.fill_form(email="wrong")
    app.checkout.submit()
    expect(app.page.locator('[data-error-for="email"]')).not_to_be_empty()

    app.page.get_by_test_id("customer-email").fill("anna@example.com")

    expect(app.page.locator('[data-error-for="email"]')).to_be_empty()
    expect(app.page.get_by_test_id("customer-email")).to_have_attribute("aria-invalid", "false")


def test_successful_order_displays_confirmation_and_order_number(app):
    app.catalog.add_to_cart("soundpods-air")
    app.checkout.open()
    app.checkout.fill_form()
    app.checkout.submit()

    expect(app.checkout.success_modal).to_be_visible()
    order_number = app.page.get_by_test_id("order-number")
    expect(order_number).to_have_text(re.compile(r"^TS-\d{6}$"))


def test_successful_order_clears_the_cart(app):
    app.catalog.add_to_cart("soundpods-air")
    app.checkout.open()
    app.checkout.fill_form()
    app.checkout.submit()
    expect(app.checkout.success_modal).to_be_visible()

    app.page.get_by_test_id("finish-order").click()
    app.cart.open()

    expect(app.cart.count).to_have_text("0")
    expect(app.cart.empty_state).to_be_visible()


def test_escape_key_closes_checkout_modal(app):
    app.catalog.add_to_cart("soundpods-air")
    app.checkout.open()
    expect(app.checkout.modal).to_be_visible()

    app.page.keyboard.press("Escape")

    expect(app.checkout.modal).to_be_hidden()


def test_escape_key_closes_cart_drawer(app):
    app.cart.open()
    expect(app.cart.drawer).to_be_visible()

    app.page.keyboard.press("Escape")

    expect(app.cart.drawer).to_have_attribute("aria-hidden", "true")
