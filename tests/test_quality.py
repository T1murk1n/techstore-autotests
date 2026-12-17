"""Проверки технического качества клиентского приложения."""

import pytest


@pytest.mark.smoke
def test_page_load_has_no_uncaught_javascript_errors(app):
    assert app.browser_errors == [], "Необработанные JavaScript-ошибки: " + "; ".join(app.browser_errors)
