import pytest

from tests.factories.pages import make_bread_page
from tests.helpers.http import assert_response, request, soup, text
from tests.support.cases import Case, ids
from tests.support.compat import Query

FORM_CASES = [
    Case("T-SEARCH-001-FUNC-001", "normal", {"path": "/breads/"}, {"status": 200}, note="아무 페이지 헤더"),
    Case("T-SEARCH-001-FUNC-002", "normal", {"path": "/search"}, {"status": 301, "location": "/search/"}, note="슬래시 없는 주소"),
]


@pytest.mark.func
@pytest.mark.feature("F-SEARCH-001")
@pytest.mark.parametrize("case", FORM_CASES, ids=ids(FORM_CASES))
def test_header_has_search_form(client, case):
    # Given: 기준 데이터
    # When: 페이지 또는 /search를 연다
    resp = request(client, case.when)
    # Then: 헤더에 GET 검색 폼(q)이 있고, /search는 /search/로 간다
    assert_response(resp, case.then)
    if resp.status_code == 200:
        form = soup(resp).select_one("form.search")
        assert form["action"] == "/search" and form["method"].lower() == "get"
        assert form.select_one('input[name="q"]') is not None


EMPTY = "You didn’t search for anything!"
EMPTY_CASES = [
    Case("T-SEARCH-002-FUNC-001", "missing", {"path": "/search/"}, {"status": 200, "h1": "Search results", "contains": [EMPTY]}),
    Case("T-SEARCH-002-FUNC-002", "missing", {"path": "/search/", "query": {"q": ""}}, {"status": 200, "h1": "Search results", "contains": [EMPTY]}),
]


@pytest.mark.func
@pytest.mark.feature("F-SEARCH-002")
@pytest.mark.parametrize("case", EMPTY_CASES, ids=ids(EMPTY_CASES))
def test_search_without_query_shows_hint(client, case):
    # Given: 검색어 없음
    # When: 검색 화면을 연다
    resp = request(client, case.when)
    # Then: 빈 검색 안내
    assert_response(resp, case.then)


RESULT_CASES = [
    Case("T-SEARCH-003-FUNC-001", "normal", {"path": "/search/", "query": {"q": "bread"}},
         {"status": 200, "contains": ["You searched for", "Blog post:", "Bread"], "not_contains": ["No results found"]}),
    Case("T-SEARCH-003-FUNC-002", "normal", {"path": "/search/", "query": {"q": "Reykjavik"}},
         {"status": 200, "contains": ["Location:", "Reykjavik"]}),
    Case("T-SEARCH-003-FUNC-003", "invalid", {"path": "/search/", "query": {"q": "zzqqxxnothing"}},
         {"status": 200, "contains": ["No results found"]}),
]


@pytest.mark.func
@pytest.mark.feature("F-SEARCH-003")
@pytest.mark.parametrize("case", RESULT_CASES, ids=ids(RESULT_CASES))
def test_search_results_have_type_labels(client, case):
    # Given: 검색 인덱스가 만들어진 기준 데이터
    # When: 검색한다
    resp = request(client, case.when)
    # Then: 결과가 유형 라벨과 함께 나온다(순서는 보지 않음)
    assert_response(resp, case.then)


PAGE_CASES = [
    Case("T-SEARCH-004-FUNC-001", "invalid", {"path": "/search/", "query": {"q": "bread", "page": "abc"}}, {"status": 200, "contains": ["You searched for"]}),
    Case("T-SEARCH-004-FUNC-002", "boundary_below", {"path": "/search/", "query": {"q": "bread", "page": "0"}}, {"status": 200, "contains": ["You searched for"]}),
    Case("T-SEARCH-004-FUNC-003", "invalid", {"path": "/search/", "query": {"q": "bread", "page": "-1"}}, {"status": 200, "contains": ["You searched for"]}),
    Case("T-SEARCH-004-FUNC-004", "boundary_above", {"path": "/search/", "query": {"q": "bread", "page": "999"}}, {"status": 200, "contains": ["You searched for"]}),
]


@pytest.mark.func
@pytest.mark.feature("F-SEARCH-004")
@pytest.mark.parametrize("case", PAGE_CASES, ids=ids(PAGE_CASES))
def test_search_bad_page_value_does_not_error(client, case):
    # Given: 결과가 있는 검색어
    # When: 잘못된 page 값으로 검색한다
    resp = request(client, case.when)
    # Then: 오류 없이 결과 화면
    assert_response(resp, case.then)


ESCAPE_CASES = [
    Case("T-SEARCH-005-FUNC-001", "invalid", {"path": "/search/", "query": {"q": "<script>x</script>"}},
         {"status": 200, "raw_not_contains": ["<script>x"]}),
]


@pytest.mark.func
@pytest.mark.feature("F-SEARCH-005")
@pytest.mark.parametrize("case", ESCAPE_CASES, ids=ids(ESCAPE_CASES))
def test_search_query_is_escaped(client, case):
    # Given: HTML이 든 검색어
    # When: 검색한다
    resp = request(client, case.when)
    # Then: 그대로의 태그가 응답에 없다
    assert_response(resp, case.then)


LONG_CASES = [
    Case("T-SEARCH-006-FUNC-001", "boundary_above", {"path": "/search/", "query": {"q": "a" * 300}}, {"status": 200}),
]


@pytest.mark.func
@pytest.mark.feature("F-SEARCH-006")
@pytest.mark.parametrize("case", LONG_CASES, ids=ids(LONG_CASES))
def test_search_long_query(client, case):
    # Given: 300자 검색어
    # When: 검색한다
    resp = request(client, case.when)
    # Then: 200
    assert_response(resp, case.then)


QUERY_CASES = [
    Case("T-SEARCH-007-INT-001", "normal", {"path": "/search/", "query": {"q": "bread"}}, {"status": 200}),
]


@pytest.mark.int
@pytest.mark.feature("F-SEARCH-007")
@pytest.mark.parametrize("case", QUERY_CASES, ids=ids(QUERY_CASES))
def test_search_records_query_hit(client, case):
    # Given: 검색 기록 3행(기준)
    before = Query.objects.count()
    # When: 같은 검색어로 두 번 검색한다
    request(client, case.when)
    resp = request(client, case.when)
    # Then: 검색어 행이 1개 늘고(같은 검색어는 1행) 화면은 200
    assert_response(resp, case.then)
    assert Query.objects.count() == before + 1


SPACE_CASES = [
    Case("T-SEARCH-008-FUNC-001", "invalid", {"path": "/search/", "query": {"q": " "}},
         {"status": 200, "contains": [EMPTY]}, note="B-1: 레거시는 500 AttributeError"),
]


@pytest.mark.func
@pytest.mark.feature("F-SEARCH-008")
@pytest.mark.xfail(strict=True, reason="B-1 기존 버그: 공백 검색어가 500 (D-5 B안)")
@pytest.mark.parametrize("case", SPACE_CASES, ids=ids(SPACE_CASES))
def test_search_blank_query_is_handled(client, case):
    # Given: 공백만 있는 검색어
    # When: 검색한다
    resp = request(client, case.when)
    # Then: 기대 — 오류 없이 빈 검색 안내
    assert_response(resp, case.then)


SPECIAL_CASES = [
    Case("T-SEARCH-009-FUNC-001", "invalid", {"path": "/search/", "query": {"q": '"'}},
         {"status": 200}, note="B-2: 레거시는 500 OperationalError"),
]


@pytest.mark.func
@pytest.mark.feature("F-SEARCH-009")
@pytest.mark.xfail(strict=True, reason="B-2 기존 버그: 특수문자 검색어가 500 (D-5 B안)")
@pytest.mark.parametrize("case", SPECIAL_CASES, ids=ids(SPECIAL_CASES))
def test_search_special_character_is_handled(client, case):
    # Given: 큰따옴표 검색어
    # When: 검색한다
    resp = request(client, case.when)
    # Then: 기대 — 200
    assert_response(resp, case.then)


DRAFT_CASES = [
    Case("T-SEARCH-010-FUNC-001", "permission", {"path": "/search/", "query": {"q": "Zzdraft"}},
         {"status": 200, "contains": ["No results found"], "not_contains": ["Zzdraft bread"]},
         given={"title": "Zzdraft bread"}),
]


@pytest.mark.func
@pytest.mark.feature("F-SEARCH-010")
@pytest.mark.parametrize("case", DRAFT_CASES, ids=ids(DRAFT_CASES))
def test_search_excludes_draft_pages(client, case):
    # Given: 검색 인덱스에 들어간 미발행 빵
    make_bread_page(title=case.given["title"], live=False, index=True)
    # When: 그 제목으로 검색한다
    resp = request(client, case.when)
    # Then: 결과 없음
    assert_response(resp, case.then)
