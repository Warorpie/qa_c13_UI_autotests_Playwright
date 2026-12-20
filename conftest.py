import os
import pytest
from playwright.sync_api import Page


@pytest.fixture
def page(browser, request):
    page = browser.new_page()

    yield page

    #TODO: Если тест завершился с ошибкой, сохраняем скриншот
    if request.node.rep_call.failed:
        os.makedirs("screenshots", exist_ok=True)
        page.screenshot(
            path=os.path.join("screenshots", f"{request.node.name}.png"),
            full_page=True,
        )
    

    page.close()


@pytest.hookimpl(hookwrapper=True, tryfirst=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    rep = outcome.get_result()
    setattr(item, "rep_" + rep.when, rep)
