import pytest

from tests.factories.pages import make_location_page
from tests.helpers.http import assert_response, request, soup, text
from tests.support.cases import Case, ids

LIST_CASES = [
    Case("T-LOCATION-001-FUNC-001", "normal", {"path": "/locations/"},
         {"status": 200, "h1": "Locations", "count": {".location-list-item": 6}}, note="매장 6개"),
]


@pytest.mark.func
@pytest.mark.feature("F-LOCATION-001")
@pytest.mark.parametrize("case", LIST_CASES, ids=ids(LIST_CASES))
def test_location_index_lists_six(client, case):
    # Given: 기준 데이터의 매장 6개
    # When: 매장 목록을 연다
    resp = request(client, case.when)
    # Then: 6개가 나온다
    assert_response(resp, case.then)


DETAIL_CASES = [  # slug와 제목이 다른 것은 실데이터 그대로(체크리스트 F-LOCATION-002)
    Case("T-LOCATION-002-FUNC-001", "normal", {"path": "/locations/new-york/"}, {"status": 200, "contains": ["Hof", "Lækjarhús", "63.9095213"]}),
    Case("T-LOCATION-002-FUNC-002", "normal", {"path": "/locations/reykjavik/"}, {"status": 200, "contains": ["Reykjavik", "Laugavegur 36", "64.144018"]}),
    Case("T-LOCATION-002-FUNC-003", "normal", {"path": "/locations/london/"}, {"status": 200, "contains": ["Vik", "Klettsvegi 1", "63.419061"]}),
    Case("T-LOCATION-002-FUNC-004", "normal", {"path": "/locations/wellington/"}, {"status": 200, "contains": ["Selfoss", "Eyravegur", "63.9375899"]}),
    Case("T-LOCATION-002-FUNC-005", "normal", {"path": "/locations/hofn/"}, {"status": 200, "contains": ["Höfn", "Hafnarbraut", "64.2518583"]}),
    Case("T-LOCATION-002-FUNC-006", "normal", {"path": "/locations/akranes/"}, {"status": 200, "contains": ["Akranes", "Skagabraut 43", "64.3214253"]}),
]
TITLES = {"new-york": "Hof", "reykjavik": "Reykjavik", "london": "Vik", "wellington": "Selfoss",
          "hofn": "Höfn", "akranes": "Akranes"}


@pytest.mark.func
@pytest.mark.feature("F-LOCATION-002")
@pytest.mark.parametrize("case", DETAIL_CASES, ids=ids(DETAIL_CASES))
def test_location_detail_shows_title_address_and_map(client, case):
    # Given: 기준 데이터의 매장
    # When: 상세를 연다
    resp = request(client, case.when)
    # Then: 제목·주소가 보이고 지도 좌표가 페이지에 있다
    assert resp.status_code == case.then["status"]
    slug = case.when["path"].split("/")[2]
    assert text(soup(resp).find("h1")) == TITLES[slug]
    title, address, lat = case.then["contains"]
    assert address in text(soup(resp).select_one(".location-address address"))
    assert lat in resp.content.decode("utf-8"), "지도 좌표가 페이지에 없음"


HOURS_CASES = [
    Case("T-LOCATION-003-FUNC-001", "normal", {"path": "/locations/new-york/"},
         {"rows": 7, "has": [("MON", "8 a.m. - 6 p.m."), ("TUES", "8 a.m. - 8 p.m.")]},
         note="체크리스트 관측값: MON 8 a.m. - 6 p.m., TUES 8 a.m. - 8 p.m."),
    Case("T-LOCATION-003-FUNC-002", "normal", {"path": "/locations/wellington/"},
         {"rows": 7, "has": [("MON", "8 a.m. - 6 p.m."), ("TUES", "Closed"), ("SUN", "Closed")]},
         note="휴무일은 Closed"),
]


@pytest.mark.func
@pytest.mark.feature("F-LOCATION-003")
@pytest.mark.parametrize("case", HOURS_CASES, ids=ids(HOURS_CASES))
def test_location_opening_hours_table(client, case):
    # Given: 매장의 요일별 영업시간 7행
    # When: 상세를 연다
    rows = soup(request(client, case.when)).select("time.location-time")
    # Then: 7행이 요일·시간으로 보인다
    assert len(rows) == case.then["rows"]
    seen = {text(r.select_one(".day")): text(r.select_one(".hours")) for r in rows}
    for day, hours in case.then["has"]:
        assert seen.get(day) == hours, f"{day} 영업시간 {seen.get(day)!r} ≠ 기대 {hours!r}"


OPEN = "This location is currently open"
CLOSED = "Sorry, this location is currently closed"
OPEN_CASES = [  # Selfoss(wellington) 월요일 08:00–18:00. 2026-12-14는 월요일
    Case("T-LOCATION-004-FUNC-001", "boundary_below", {"path": "/locations/wellington/"}, {"text": CLOSED}, given={"now": "2026-12-14 07:59"}),
    Case("T-LOCATION-004-FUNC-002", "boundary_above", {"path": "/locations/wellington/"}, {"text": OPEN}, given={"now": "2026-12-14 08:00"}),
    Case("T-LOCATION-004-FUNC-003", "boundary_below", {"path": "/locations/wellington/"}, {"text": OPEN}, given={"now": "2026-12-14 18:00"}),
    Case("T-LOCATION-004-FUNC-004", "boundary_above", {"path": "/locations/wellington/"}, {"text": CLOSED}, given={"now": "2026-12-14 18:01"}),
]


@pytest.mark.func
@pytest.mark.feature("F-LOCATION-004")
@pytest.mark.parametrize("case", OPEN_CASES, ids=ids(OPEN_CASES))
def test_location_open_status_at_fixed_time(client, frozen_now, case):
    # Given: 시각을 고정한다
    frozen_now(case.given["now"])
    # When: 매장 상세를 연다
    resp = request(client, case.when)
    # Then: 영업 중/휴무 문구가 시각 경계에 맞게 나온다
    assert text(soup(resp).select_one(".stand-first")) == case.then["text"]


NOT_FOUND_CASES = [
    Case("T-LOCATION-005-FUNC-001", "invalid", {"path": "/locations/nope/"}, {"status": 404}),
]


@pytest.mark.func
@pytest.mark.feature("F-LOCATION-005")
@pytest.mark.parametrize("case", NOT_FOUND_CASES, ids=ids(NOT_FOUND_CASES))
def test_location_unknown_slug_is_404(client, case):
    # Given: 없는 매장 주소
    # When: 연다
    resp = request(client, case.when)
    # Then: 404
    assert_response(resp, case.then)


DRAFT_CASES = [
    Case("T-LOCATION-006-FUNC-001", "permission", {"path": "/locations/test-location-draft/"},
         {"status": 404}, given={"slug": "test-location-draft"}),
]


@pytest.mark.func
@pytest.mark.feature("F-LOCATION-006")
@pytest.mark.parametrize("case", DRAFT_CASES, ids=ids(DRAFT_CASES))
def test_location_draft_is_hidden(client, case):
    # Given: 미발행 매장 1개
    make_location_page(slug=case.given["slug"], live=False)
    # When: 익명으로 상세와 목록을 연다
    resp = request(client, case.when)
    listing = request(client, {"path": "/locations/"})
    # Then: 상세 404, 목록은 그대로 6개
    assert_response(resp, case.then)
    assert len(soup(listing).select(".location-list-item")) == 6
