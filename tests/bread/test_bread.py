import pytest

from tests.factories.pages import make_bread_page
from tests.helpers.http import assert_response, request, soup, text
from tests.support.cases import Case, ids

BREAD_SLUGS = ["anadama-bread", "anpan", "appam-hoppers", "arepa", "bagel", "baguette-french-stick-french-bread",
               "bammy", "bazin", "bhakri", "black-bread", "bolani"]

LIST_CASES = [
    Case("T-BREAD-001-FUNC-001", "normal", {"path": "/breads/"},
         {"status": 200, "h1": "Breads", "count": {"a.bread-list-item": 11}}, note="빵 11개"),
]


@pytest.mark.func
@pytest.mark.feature("F-BREAD-001")
@pytest.mark.parametrize("case", LIST_CASES, ids=ids(LIST_CASES))
def test_bread_index_lists_all_breads(client, case):
    # Given: 기준 데이터의 빵 11개
    # When: 빵 목록을 연다
    resp = request(client, case.when)
    # Then: 11개 모두 상세 링크로 나온다
    assert_response(resp, case.then)
    hrefs = {a["href"] for a in soup(resp).select("a.bread-list-item")}
    assert hrefs == {f"/breads/{s}/" for s in BREAD_SLUGS}


PAGE_CASES = [
    Case("T-BREAD-002-FUNC-001", "boundary_below", {"path": "/breads/"},
         {"status": 200, "count": {"a.bread-list-item": 11, "a.page-link.next": 0}},
         given={"extra": 0}, note="11개 ≤ 12 → 한 페이지, 다음 링크 없음"),
    Case("T-BREAD-002-FUNC-002", "boundary_above", {"path": "/breads/"},
         {"status": 200, "count": {"a.bread-list-item": 12, "a.page-link.next": 1}},
         given={"extra": 2}, note="13개 → 1페이지 12개 + 다음 링크"),
    Case("T-BREAD-002-FUNC-003", "boundary_above", {"path": "/breads/", "query": {"page": "2"}},
         {"status": 200, "count": {"a.bread-list-item": 1}},
         given={"extra": 2}, note="13개 → 2페이지 1개"),
]


@pytest.mark.func
@pytest.mark.feature("F-BREAD-002")
@pytest.mark.parametrize("case", PAGE_CASES, ids=ids(PAGE_CASES))
def test_bread_index_paginates_by_twelve(client, case):
    # Given: 기준 빵 11개 + factory 빵 extra개
    for _ in range(case.given["extra"]):
        make_bread_page(index=False)
    # When: 목록(또는 다음 페이지)을 연다
    resp = request(client, case.when)
    # Then: 12개 단위로 나뉜다
    assert_response(resp, case.then)


DETAIL = [  # slug, 제목, 원산지(첫 줄), 종류
    ("anadama-bread", "Anadama", "United States (New England)", "Yeast bread"),
    ("anpan", "Anpan", "Japan", "Sweet bun"),
    ("appam-hoppers", "Appam", "India (Kerala)", "Varies widely"),
    ("arepa", "Arepa", "South America (Northern)", "Cornbread"),
    ("bagel", "Bagel", "Polish/Ashkenazi Jewish", "Yeast bread"),
    ("baguette-french-stick-french-bread", "Baguette", "France", "Yeast bread"),
    ("bammy", "Bammy", "Jamaica", "Flatbread"),
    ("bazin", "Bazin", "Libya", "Unleavened bread"),
    ("bhakri", "Bhakri", "India", "Unleavened Flatbread"),
    ("black-bread", "Black bread", "Scandinavia", "Rye bread"),
    ("bolani", "Bolani", "Afghanistan", "Flatbread"),
]
DETAIL_CASES = [
    Case("T-BREAD-003-FUNC-001", "normal", {"path": "/breads/anadama-bread/"}, {"status": 200, "h1": "Anadama", "contains": ["Origin", "United States (New England)", "Type", "Yeast bread"]}),
    Case("T-BREAD-003-FUNC-002", "normal", {"path": "/breads/anpan/"}, {"status": 200, "h1": "Anpan", "contains": ["Origin", "Japan", "Type", "Sweet bun"]}),
    Case("T-BREAD-003-FUNC-003", "normal", {"path": "/breads/appam-hoppers/"}, {"status": 200, "h1": "Appam", "contains": ["Origin", "India (Kerala)", "Type", "Varies widely"]}),
    Case("T-BREAD-003-FUNC-004", "normal", {"path": "/breads/arepa/"}, {"status": 200, "h1": "Arepa", "contains": ["Origin", "South America (Northern)", "Type", "Cornbread"]}),
    Case("T-BREAD-003-FUNC-005", "normal", {"path": "/breads/bagel/"}, {"status": 200, "h1": "Bagel", "contains": ["Origin", "Polish/Ashkenazi Jewish", "Type", "Yeast bread"]}),
    Case("T-BREAD-003-FUNC-006", "normal", {"path": "/breads/baguette-french-stick-french-bread/"}, {"status": 200, "h1": "Baguette", "contains": ["Origin", "France", "Type", "Yeast bread"]}),
    Case("T-BREAD-003-FUNC-007", "normal", {"path": "/breads/bammy/"}, {"status": 200, "h1": "Bammy", "contains": ["Origin", "Jamaica", "Type", "Flatbread"]}),
    Case("T-BREAD-003-FUNC-008", "normal", {"path": "/breads/bazin/"}, {"status": 200, "h1": "Bazin", "contains": ["Origin", "Libya", "Type", "Unleavened bread"]}),
    Case("T-BREAD-003-FUNC-009", "normal", {"path": "/breads/bhakri/"}, {"status": 200, "h1": "Bhakri", "contains": ["Origin", "India", "Type", "Unleavened Flatbread"]}),
    Case("T-BREAD-003-FUNC-010", "normal", {"path": "/breads/black-bread/"}, {"status": 200, "h1": "Black bread", "contains": ["Origin", "Scandinavia", "Type", "Rye bread"]}),
    Case("T-BREAD-003-FUNC-011", "normal", {"path": "/breads/bolani/"}, {"status": 200, "h1": "Bolani", "contains": ["Origin", "Afghanistan", "Type", "Flatbread"]}),
]


@pytest.mark.func
@pytest.mark.feature("F-BREAD-003")
@pytest.mark.parametrize("case", DETAIL_CASES, ids=ids(DETAIL_CASES))
def test_bread_detail_shows_name_origin_type(client, case):
    # Given: 기준 데이터의 빵
    # When: 상세를 연다
    resp = request(client, case.when)
    # Then: 이름·원산지·종류가 보인다
    assert_response(resp, case.then)


NOT_FOUND_CASES = [
    Case("T-BREAD-004-FUNC-001", "invalid", {"path": "/breads/nope/"}, {"status": 404}),
]


@pytest.mark.func
@pytest.mark.feature("F-BREAD-004")
@pytest.mark.parametrize("case", NOT_FOUND_CASES, ids=ids(NOT_FOUND_CASES))
def test_bread_unknown_slug_is_404(client, case):
    # Given: 없는 빵 주소
    # When: 연다
    resp = request(client, case.when)
    # Then: 404
    assert_response(resp, case.then)


DRAFT_CASES = [
    Case("T-BREAD-005-FUNC-001", "permission", {"path": "/breads/test-bread-draft/"},
         {"status": 404}, given={"slug": "test-bread-draft"}, note="미발행 빵은 익명에게 404, 목록 11개 그대로"),
]


@pytest.mark.func
@pytest.mark.feature("F-BREAD-005")
@pytest.mark.parametrize("case", DRAFT_CASES, ids=ids(DRAFT_CASES))
def test_bread_draft_is_hidden(client, case):
    # Given: 미발행 빵 1개
    make_bread_page(slug=case.given["slug"], live=False)
    # When: 익명으로 상세와 목록을 연다
    resp = request(client, case.when)
    listing = request(client, {"path": "/breads/"})
    # Then: 상세는 404, 목록은 그대로 11개
    assert_response(resp, case.then)
    assert len(soup(listing).select("a.bread-list-item")) == 11
