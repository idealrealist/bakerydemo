import re
from pathlib import Path

import pytest

from tests.factories.pages import make_bread_page
from tests.helpers.http import assert_json_shape, assert_response, request
from tests.support.cases import Case, ids

SNAP = Path(__file__).resolve().parent.parent / "fixtures"

LIST_CASES = [
    Case("T-API-001-REG-001", "normal", {"path": "/api/v2/pages/"},
         {"status": 200, "total_count": 30, "items": 20, "snapshot": "api_pages_list.json"}),
]


@pytest.mark.reg
@pytest.mark.feature("F-API-001")
@pytest.mark.parametrize("case", LIST_CASES, ids=ids(LIST_CASES))
def test_api_pages_list_shape(client, case):
    # Given: 공개 페이지 30개
    # When: 페이지 목록 API를 부른다
    resp = request(client, case.when)
    # Then: 키 구조가 기준 스냅샷과 같고 total_count 30, 기본 20개, 첫 항목은 홈
    assert_response(resp, case.then)
    assert_json_shape(resp, SNAP / case.then["snapshot"])
    first = resp.json()["items"][0]
    assert (first["id"], first["meta"]["type"]) == (60, "base.HomePage")


DETAIL_CASES = [
    Case("T-API-002-REG-001", "normal", {"path": "/api/v2/pages/3/"},
         {"status": 200, "snapshot": "api_pages_detail.json"}),
    Case("T-API-002-REG-002", "invalid", {"path": "/api/v2/pages/99999/"}, {"status": 404}),
]


@pytest.mark.reg
@pytest.mark.feature("F-API-002")
@pytest.mark.parametrize("case", DETAIL_CASES, ids=ids(DETAIL_CASES))
def test_api_page_detail_shape(client, case):
    # Given: 빵 인덱스 페이지(id 3)
    # When: 상세 API를 부른다
    resp = request(client, case.when)
    # Then: 키 구조가 기준과 같다(meta.parent 포함). 없는 id는 404
    assert_response(resp, case.then)
    if "snapshot" in case.then:
        assert_json_shape(resp, SNAP / case.then["snapshot"])


PARAM_CASES = [
    Case("T-API-003-FUNC-001", "normal", {"path": "/api/v2/pages/", "query": {"type": "breads.BreadPage"}}, {"status": 200, "total_count": 11}),
    Case("T-API-003-FUNC-002", "normal", {"path": "/api/v2/pages/", "query": {"type": "blog.BlogPage"}}, {"status": 200, "total_count": 6}),
    Case("T-API-003-FUNC-003", "normal", {"path": "/api/v2/pages/", "query": {"child_of": "3"}}, {"status": 200, "total_count": 11}),
    Case("T-API-003-FUNC-004", "normal", {"path": "/api/v2/pages/", "query": {"search": "bread"}}, {"status": 200, "total_count": 6}),
    Case("T-API-003-FUNC-005", "normal", {"path": "/api/v2/pages/", "query": {"fields": "*", "limit": "1"}},
         {"status": 200, "meta_keys": ["show_in_menus", "seo_title", "search_description", "alias_of"]}),
]


@pytest.mark.func
@pytest.mark.feature("F-API-003")
@pytest.mark.parametrize("case", PARAM_CASES, ids=ids(PARAM_CASES))
def test_api_filters_fields_search(client, case):
    # Given: 기준 데이터
    # When: 필터·필드·검색 파라미터로 부른다
    resp = request(client, case.when)
    # Then: 개수가 맞고, fields=* 이면 meta가 확장된다
    assert_response(resp, case.then)
    for key in case.then.get("meta_keys", []):
        assert key in resp.json()["items"][0]["meta"], f"meta에 {key} 없음"


LIMIT_CASES = [
    Case("T-API-004-FUNC-001", "boundary_below", {"path": "/api/v2/pages/", "query": {"limit": "20"}}, {"status": 200, "items": 20}),
    Case("T-API-004-FUNC-002", "boundary_above", {"path": "/api/v2/pages/", "query": {"limit": "21"}}, {"status": 400}),
    Case("T-API-004-FUNC-003", "boundary_below", {"path": "/api/v2/pages/", "query": {"limit": "0"}}, {"status": 200, "items": 0}),
    Case("T-API-004-FUNC-004", "invalid", {"path": "/api/v2/pages/", "query": {"limit": "-1"}}, {"status": 400}),
    Case("T-API-004-FUNC-005", "invalid", {"path": "/api/v2/pages/", "query": {"limit": "x"}}, {"status": 400}),
    Case("T-API-004-FUNC-006", "invalid", {"path": "/api/v2/pages/", "query": {"offset": "-1"}}, {"status": 400}),
    Case("T-API-004-FUNC-007", "boundary_above", {"path": "/api/v2/pages/", "query": {"offset": "999"}}, {"status": 200, "items": 0}),
    Case("T-API-004-FUNC-008", "normal", {"path": "/api/v2/pages/", "query": {"limit": "2", "offset": "5"}}, {"status": 200, "items": 2, "first_id": 37}),
]


@pytest.mark.func
@pytest.mark.feature("F-API-004")
@pytest.mark.parametrize("case", LIMIT_CASES, ids=ids(LIMIT_CASES))
def test_api_limit_offset_boundaries(client, case):
    # Given: 공개 페이지 30개, limit 최대 20
    # When: limit·offset을 바꿔 부른다
    resp = request(client, case.when)
    # Then: 경계 안은 200, 밖은 400
    assert_response(resp, case.then)
    if "first_id" in case.then:
        assert resp.json()["items"][0]["id"] == case.then["first_id"]


BAD_PARAM_CASES = [
    Case("T-API-005-FUNC-001", "invalid", {"path": "/api/v2/pages/", "query": {"type": "foo.Bar"}}, {"status": 400, "json_keys": ["message"]}),
    Case("T-API-005-FUNC-002", "invalid", {"path": "/api/v2/pages/", "query": {"fields": "body"}}, {"status": 400, "json_keys": ["message"]}),
    Case("T-API-005-FUNC-003", "invalid", {"path": "/api/v2/pages/", "query": {"foo": "1"}}, {"status": 400, "json_keys": ["message"]}),
]


@pytest.mark.func
@pytest.mark.feature("F-API-005")
@pytest.mark.parametrize("case", BAD_PARAM_CASES, ids=ids(BAD_PARAM_CASES))
def test_api_bad_parameter_is_400(client, case):
    # Given: 잘못된 파라미터
    # When: 부른다
    resp = request(client, case.when)
    # Then: 400 + message 키(문구는 보지 않음)
    assert_response(resp, case.then)


IMAGE_CASES = [
    Case("T-API-006-REG-001", "normal", {"path": "/api/v2/images/"},
         {"status": 200, "total_count": 37, "snapshot": "api_images_list.json"}),
    Case("T-API-006-REG-002", "invalid", {"path": "/api/v2/images/1/"}, {"status": 404}),
]


@pytest.mark.reg
@pytest.mark.feature("F-API-006")
@pytest.mark.parametrize("case", IMAGE_CASES, ids=ids(IMAGE_CASES))
def test_api_images_list_shape(client, case):
    # Given: 이미지 37개
    # When: 이미지 API를 부른다
    resp = request(client, case.when)
    # Then: 키 구조가 기준과 같고 37개, 유형은 wagtailimages.Image
    assert_response(resp, case.then)
    if "snapshot" in case.then:
        assert_json_shape(resp, SNAP / case.then["snapshot"])
        assert resp.json()["items"][0]["meta"]["type"] == "wagtailimages.Image"


DOC_CASES = [
    Case("T-API-007-FUNC-001", "normal", {"path": "/api/v2/documents/"},
         {"status": 200, "json": {"meta": {"total_count": 0}, "items": []}}),
]


@pytest.mark.func
@pytest.mark.feature("F-API-007")
@pytest.mark.parametrize("case", DOC_CASES, ids=ids(DOC_CASES))
def test_api_documents_empty(client, case):
    # Given: 문서 0개
    # When: 문서 API를 부른다
    resp = request(client, case.when)
    # Then: 빈 목록
    assert_response(resp, case.then)


FIND_CASES = [
    Case("T-API-008-FUNC-001", "normal", {"path": "/api/v2/pages/find/", "query": {"html_path": "/blog/"}},
         {"status": 302, "location": "/api/v2/pages/61/"}),
]


@pytest.mark.func
@pytest.mark.feature("F-API-008")
@pytest.mark.parametrize("case", FIND_CASES, ids=ids(FIND_CASES))
def test_api_find_by_html_path(client, case):
    # Given: 블로그 인덱스(id 61)
    # When: html_path로 찾는다
    resp = request(client, case.when)
    # Then: 그 페이지 상세로 리다이렉트
    assert_response(resp, case.then)


DRAFT_CASES = [
    Case("T-API-009-FUNC-001", "permission", {"path": "/api/v2/pages/"}, {"status": 200, "total_count": 30, "loc": 30}),
]


@pytest.mark.func
@pytest.mark.feature("F-API-009", "F-API-010")
@pytest.mark.parametrize("case", DRAFT_CASES, ids=ids(DRAFT_CASES))
def test_api_and_sitemap_exclude_drafts(client, case):
    # Given: 미발행 빵 1개
    make_bread_page(live=False, index=False)
    # When: 페이지 API와 sitemap을 부른다
    resp = request(client, case.when)
    sitemap = request(client, {"path": "/sitemap.xml"})
    # Then: 둘 다 공개 페이지 30개 그대로
    assert_response(resp, case.then)
    assert sitemap.content.decode("utf-8").count("<loc>") == case.then["loc"]


SITEMAP_CASES = [
    Case("T-API-010-REG-001", "normal", {"path": "/sitemap.xml"}, {"status": 200, "loc": 30}),
]


@pytest.mark.reg
@pytest.mark.feature("F-API-010")
@pytest.mark.parametrize("case", SITEMAP_CASES, ids=ids(SITEMAP_CASES))
def test_sitemap_lists_public_pages(client, case):
    # Given: 공개 페이지 30개
    # When: sitemap.xml을 부른다
    resp = request(client, case.when)
    # Then: XML, <loc> 30개, 각각 <lastmod>
    assert_response(resp, case.then)
    assert resp["Content-Type"].startswith("application/xml")
    body = resp.content.decode("utf-8")
    urls = re.findall(r"<url>.*?</url>", body, re.S)
    assert len(urls) == case.then["loc"]
    assert all("<lastmod>" in u for u in urls)
