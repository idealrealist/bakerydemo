"""실제 브라우저(Chromium)로 JS 동작을 검증한다 — jQuery/Bootstrap 교체(Phase 3)의 방화벽."""
import pytest

from tests.factories.pages import make_menu_child
from tests.support.cases import Case, ids

TOGGLE_CASES = [
    Case("T-NAV-003-FUNC-001", "normal", {"path": "/", "width": 375}, {"after_open": True, "after_close": False}),
]


@pytest.mark.func
@pytest.mark.browser
@pytest.mark.feature("F-NAV-003")
@pytest.mark.parametrize("case", TOGGLE_CASES, ids=ids(TOGGLE_CASES))
def test_mobile_menu_toggle_opens_and_closes(browser_page, case):
    # Given: 폭 375px 브라우저
    page = browser_page(case.when["width"], case.when["path"])
    nav = page.locator("#main-navigation")
    assert not nav.is_visible(), "좁은 화면에서 처음부터 메뉴가 펼쳐져 있음"
    # When: ☰ 버튼을 눌러 열고, 다시 눌러 닫는다
    page.click("button.navbar-toggle")
    page.wait_for_timeout(600)
    opened = nav.is_visible()
    page.click("button.navbar-toggle")
    page.wait_for_timeout(600)
    closed_visible = nav.is_visible()
    # Then: 열렸다가 닫힌다
    assert opened is case.then["after_open"]
    assert closed_visible is case.then["after_close"]


DROPDOWN_CASES = [
    Case("T-NAV-002-FUNC-002", "normal", {"path": "/", "width": 1280}, {"visible": True}),
]


@pytest.mark.func
@pytest.mark.browser
@pytest.mark.feature("F-NAV-002")
@pytest.mark.parametrize("case", DROPDOWN_CASES, ids=ids(DROPDOWN_CASES))
def test_menu_dropdown_opens_on_click(browser_page, case):
    # Given: Breads 아래 메뉴 자식 1개, 넓은 화면
    from bakerydemo.breads.models import BreadsIndexPage
    make_menu_child(BreadsIndexPage.objects.get(), title="Menu child bread")
    page = browser_page(case.when["width"], case.when["path"])
    menu = page.locator("#main-navigation ul.dropdown-menu")
    assert not menu.is_visible()
    # When: 드롭다운 토글을 누른다
    page.click("#main-navigation a.dropdown-toggle")
    page.wait_for_timeout(300)
    # Then: 하위 메뉴가 보인다
    assert menu.is_visible() is case.then["visible"]
