import pytest

from tests.factories.pages import make_menu_child, make_menu_page_under_home
from tests.helpers.http import assert_response, request, soup, text
from tests.support.cases import Case, ids

MENU = ["/breads/", "/locations/", "/blog/", "/gallery/", "/contact-us/", "/about/"]


def menu_links(resp):
    return [a["href"] for a in soup(resp).select("#main-navigation li > a[role=menuitem]")]


MENU_CASES = [
    Case(tid, "normal", {"path": path}, {"status": 200, "order": MENU, "active": path})
    for tid, path in [("T-NAV-001-FUNC-001", "/breads/"), ("T-NAV-001-FUNC-002", "/locations/"),
                      ("T-NAV-001-FUNC-003", "/blog/"), ("T-NAV-001-FUNC-004", "/gallery/"),
                      ("T-NAV-001-FUNC-005", "/contact-us/"), ("T-NAV-001-FUNC-006", "/about/")]
]


@pytest.mark.func
@pytest.mark.feature("F-NAV-001")
@pytest.mark.parametrize("case", MENU_CASES, ids=ids(MENU_CASES))
def test_top_menu_order_and_active(client, case):
    # Given: 메뉴에 표시되는 홈 아래 페이지 6개
    # When: 메뉴 페이지 하나를 연다
    resp = request(client, case.when)
    # Then: 6개가 정해진 순서로 나오고 현재 페이지 항목만 active
    assert_response(resp, case.then)
    assert menu_links(resp) == case.then["order"]
    active = [li.select_one("a")["href"] for li in soup(resp).select("#main-navigation li.active")]
    assert active == [case.then["active"]]


DROPDOWN_CASES = [
    Case("T-NAV-002-FUNC-001", "normal", {"path": "/"}, {"status": 200}, given={"child": True},
         note="기준 데이터엔 드롭다운 0개 → 메뉴 자식 1개 추가 시 1개"),
]


@pytest.mark.func
@pytest.mark.feature("F-NAV-002")
@pytest.mark.parametrize("case", DROPDOWN_CASES, ids=ids(DROPDOWN_CASES))
def test_menu_dropdown_appears_with_children(client, case):
    # Given: 기준 데이터(드롭다운 없음)
    before = soup(request(client, case.when)).select("#main-navigation ul.dropdown-menu")
    from bakerydemo.breads.models import BreadsIndexPage
    make_menu_child(BreadsIndexPage.objects.get(), title="Menu child bread")
    # When: 메뉴 자식을 추가한 뒤 다시 연다
    resp = request(client, case.when)
    # Then: Breads 항목에 드롭다운 1개와 그 자식 링크
    assert_response(resp, case.then)
    assert len(before) == 0
    menus = soup(resp).select("#main-navigation ul.dropdown-menu")
    assert len(menus) == 1
    assert "Menu child bread" in text(menus[0])
    assert soup(resp).select_one("#main-navigation a.dropdown-toggle[data-toggle=dropdown]") is not None


LOGO_CASES = [
    Case("T-NAV-004-FUNC-001", "normal", {"path": "/blog/"}, {"status": 200}),
]


@pytest.mark.func
@pytest.mark.feature("F-NAV-004")
@pytest.mark.parametrize("case", LOGO_CASES, ids=ids(LOGO_CASES))
def test_logo_links_home(client, case):
    # Given: 아무 하위 페이지
    # When: 연다
    resp = request(client, case.when)
    # Then: 로고는 홈으로 가는 "The Wagtail Bakery"
    assert_response(resp, case.then)
    logo = soup(resp).select_one("a.logo")
    assert logo["href"] == "/" and text(logo) == "The Wagtail Bakery"


CRUMB_CASES = [
    Case("T-NAV-005-FUNC-001", "normal", {"path": "/blog/"}, {"status": 200, "count": {"ol.breadcrumb": 1}}, given={"active": "Blog"}),
    Case("T-NAV-005-FUNC-002", "boundary_below", {"path": "/"}, {"status": 200, "count": {"ol.breadcrumb": 0}}),
]


@pytest.mark.func
@pytest.mark.feature("F-NAV-005")
@pytest.mark.parametrize("case", CRUMB_CASES, ids=ids(CRUMB_CASES))
def test_breadcrumbs(client, case):
    # Given: 하위 페이지 또는 홈
    # When: 연다
    resp = request(client, case.when)
    # Then: 하위 페이지는 홈 링크 + 현재 항목, 홈은 브레드크럼 없음
    assert_response(resp, case.then)
    if "active" in case.given:
        crumb = soup(resp).select_one("ol.breadcrumb")
        assert crumb.select_one('a[href="/"]') is not None
        assert text(crumb.select_one("li.active")) == case.given["active"]


FOOTER_CASES = [
    Case("T-NAV-006-FUNC-001", "normal", {"path": "/"},
         {"status": 200, "contains": ["Copyright The Wagtail Bakery, 2019. All rights reserved."]},
         given={"hosts": ["github.com", "twitter.com", "wagtail.org"]}),
]


@pytest.mark.func
@pytest.mark.feature("F-NAV-006")
@pytest.mark.parametrize("case", FOOTER_CASES, ids=ids(FOOTER_CASES))
def test_footer_text_and_links(client, case):
    # Given: FooterText 스니펫
    # When: 페이지를 연다
    resp = request(client, case.when)
    # Then: 푸터 문구와 외부 링크 3종
    assert_response(resp, case.then)
    hrefs = " ".join(a["href"] for a in soup(resp).select("footer a[href]"))
    for host in case.given["hosts"]:
        assert host in hrefs, f"푸터에 {host} 링크 없음"


HEAD_CASES = [
    Case("T-NAV-007-FUNC-001", "normal", {"path": "/"}, {"status": 200}, given={"title": "Wagtail demo bakery"}),
]


@pytest.mark.func
@pytest.mark.feature("F-NAV-007")
@pytest.mark.parametrize("case", HEAD_CASES, ids=ids(HEAD_CASES))
def test_head_title_and_description(client, case):
    # Given: 홈의 seo_title "Home"
    # When: 홈을 연다
    resp = request(client, case.when)
    # Then: <title>에 사이트 접두어와 seo_title, meta description 태그가 있다
    assert_response(resp, case.then)
    title = text(soup(resp).find("title"))
    assert case.given["title"] in title and "Home" in title
    assert soup(resp).select_one('meta[name="description"]') is not None


USERBAR_CASES = [
    Case("T-NAV-008-FUNC-001", "permission", {"path": "/"}, {"status": 200}, given={"staff": False}),
    Case("T-NAV-008-FUNC-002", "permission", {"path": "/"}, {"status": 200}, given={"staff": True}),
]


@pytest.mark.func
@pytest.mark.feature("F-NAV-008")
@pytest.mark.parametrize("case", USERBAR_CASES, ids=ids(USERBAR_CASES))
def test_userbar_only_for_staff(client, django_user_model, case):
    # Given: 익명 또는 staff 로그인
    if case.given["staff"]:
        client.force_login(django_user_model.objects.create_superuser("staff", "staff@example.com", "pw-for-tests-only"))
    # When: 홈을 연다
    resp = request(client, case.when)
    # Then: staff에게만 편집 바가 있다
    assert_response(resp, case.then)
    assert ("wagtail-userbar" in resp.content.decode("utf-8")) is case.given["staff"]


ABOUT_CASES = [
    Case("T-NAV-009-FUNC-001", "normal", {"path": "/about/"}, {"status": 200, "h1": "About"}),
]


@pytest.mark.func
@pytest.mark.feature("F-NAV-009")
@pytest.mark.parametrize("case", ABOUT_CASES, ids=ids(ABOUT_CASES))
def test_about_page(client, case):
    # Given: About 표준 페이지
    # When: 연다
    resp = request(client, case.when)
    # Then: 200, h1 About
    assert_response(resp, case.then)


DRAFT_MENU_CASES = [
    Case("T-NAV-010-FUNC-001", "permission", {"path": "/"}, {"status": 200, "order": MENU}),
]


@pytest.mark.func
@pytest.mark.feature("F-NAV-010")
@pytest.mark.parametrize("case", DRAFT_MENU_CASES, ids=ids(DRAFT_MENU_CASES))
def test_draft_page_not_in_menu(client, case):
    # Given: 홈 아래 메뉴 표시 설정된 미발행 페이지
    make_menu_page_under_home(live=False)
    # When: 홈을 연다
    resp = request(client, case.when)
    # Then: 메뉴는 기준 6개 그대로
    assert_response(resp, case.then)
    assert menu_links(resp) == case.then["order"]
