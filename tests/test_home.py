"""Проверки главной страницы и основной навигации."""

import re

import pytest
from playwright.sync_api import expect


@pytest.mark.smoke
@pytest.mark.regression
def test_homepage_opens_with_expected_title(app):
    """Главная страница открывается и имеет корректный заголовок."""
    app.home.assert_loaded()


@pytest.mark.smoke
def test_brand_logo_is_visible_and_links_to_home(app):
    app.home.logo.wait_for(state="visible")
    expect(app.home.logo).to_have_attribute("href", "#home")


def test_main_navigation_contains_catalog_link(app):
    link = app.page.get_by_test_id("nav-catalog")
    expect(link).to_be_visible()
    expect(link).to_have_attribute("href", "#catalog")


def test_hero_button_navigates_to_catalog(app):
    app.home.hero_catalog_link.click()
    expect(app.page).to_have_url(re.compile(r".*#catalog$"))


def test_benefits_section_contains_four_advantages(app):
    expect(app.home.benefits.locator(":scope > div")).to_have_count(4)


def test_search_toggle_focuses_catalog_search(app):
    app.page.get_by_test_id("search-toggle").click()
    expect(app.page).to_have_url(re.compile(r".*#catalog$"))
    expect(app.catalog.search).to_be_focused()


def test_mobile_navigation_can_be_opened(app):
    app.page.set_viewport_size({"width": 390, "height": 844})
    app.page.get_by_test_id("mobile-menu").click()
    expect(app.page.get_by_role("navigation", name="Основная навигация")).to_be_visible()
