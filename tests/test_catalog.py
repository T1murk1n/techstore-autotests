"""Проверки каталога: карточки, поиск, фильтры и сортировка."""

import pytest
from playwright.sync_api import expect


@pytest.mark.smoke
@pytest.mark.regression
def test_catalog_displays_eight_products(app):
    expect(app.catalog.cards).to_have_count(8)
    expect(app.catalog.count).to_have_text("8 товаров")


def test_each_product_card_has_name_price_and_image(app):
    for product_id in app.catalog.visible_product_ids():
        card = app.catalog.product_card(product_id)
        expect(card.get_by_test_id("product-name")).to_be_visible()
        expect(card.get_by_test_id("product-price")).to_contain_text("₽")
        expect(card.locator("img")).to_have_attribute("alt")


def test_all_product_images_load_successfully(app):
    images = app.page.locator('[data-testid="product-card"] img')
    for index in range(images.count()):
        image = images.nth(index)
        image.scroll_into_view_if_needed()
        image.evaluate("image => image.decode()")
        assert image.evaluate("image => image.naturalWidth") > 0


def test_search_finds_product_by_partial_name(app):
    app.catalog.search.fill("Soundwave")
    expect(app.catalog.cards).to_have_count(1)
    expect(app.catalog.product_card("soundwave-pro")).to_be_visible()


def test_search_is_case_insensitive(app):
    app.catalog.search.fill("SOUNDWAVE")
    expect(app.catalog.cards).to_have_count(1)
    expect(app.catalog.product_card("soundwave-pro")).to_be_visible()


def test_search_finds_product_by_description(app):
    app.catalog.search.fill("шумоподавлением")
    expect(app.catalog.cards).to_have_count(1)
    expect(app.catalog.product_card("soundwave-pro")).to_be_visible()


def test_search_without_matches_shows_empty_state(app):
    app.catalog.search.fill("несуществующий товар xyz")
    expect(app.catalog.cards).to_have_count(0)
    expect(app.catalog.empty_state).to_be_visible()
    expect(app.catalog.count).to_have_text("0 товаров")


def test_reset_filters_restores_full_catalog(app):
    app.catalog.filter_by("audio")
    app.catalog.search.fill("ничего не найдено")
    expect(app.catalog.empty_state).to_be_visible()

    app.catalog.by_test_id("reset-filters").click()

    expect(app.catalog.cards).to_have_count(8)
    expect(app.catalog.search).to_have_value("")
    expect(app.catalog.sort).to_have_value("featured")
    expect(app.catalog.by_test_id("filter-all")).to_have_class("filter-chip active")


@pytest.mark.parametrize(
    ("category", "expected_count", "expected_ids"),
    [
        ("audio", 3, {"soundwave-pro", "studio-beats", "soundpods-air"}),
        ("computers", 2, {"airbook-14", "mechanic-keys"}),
        ("gadgets", 3, {"pixel-watch", "pocket-cam", "smart-hub"}),
    ],
)
def test_category_filter_returns_only_matching_products(app, category, expected_count, expected_ids):
    app.catalog.filter_by(category)
    actual_ids = set(app.catalog.visible_product_ids())
    assert len(actual_ids) == expected_count
    assert actual_ids == expected_ids


def test_search_and_category_filter_work_together(app):
    app.catalog.filter_by("audio")
    app.catalog.search.fill("SoundPods")
    expect(app.catalog.cards).to_have_count(1)
    expect(app.catalog.product_card("soundpods-air")).to_be_visible()


def test_price_sort_ascending_places_cheapest_product_first(app):
    app.catalog.sort.select_option("price-asc")
    assert app.catalog.visible_product_ids()[0] == "soundpods-air"


def test_price_sort_descending_places_most_expensive_product_first(app):
    app.catalog.sort.select_option("price-desc")
    assert app.catalog.visible_product_ids()[0] == "airbook-14"


def test_name_sort_orders_products_alphabetically(app):
    app.catalog.sort.select_option("name-asc")
    assert app.catalog.visible_product_ids() == [
        "airbook-14",
        "mechanic-keys",
        "pixel-watch",
        "pocket-cam",
        "smart-hub",
        "soundpods-air",
        "soundwave-pro",
        "studio-beats",
    ]


def test_category_filter_can_be_reset_to_all_products(app):
    app.catalog.filter_by("computers")
    expect(app.catalog.cards).to_have_count(2)
    app.catalog.filter_by("all")
    expect(app.catalog.cards).to_have_count(8)
