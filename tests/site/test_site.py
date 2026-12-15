import pytest

from tests.helpers.http import assert_response, request, soup, text
from tests.support.cases import Case, ids

NOT_FOUND_CASES = [
    Case("T-SITE-001-FUNC-001", "invalid", {"path": "/nope-xyz/"}, {"status": 404, "h1": "Page not found"},
         given={"debug": False}, note="DEBUG=False에서 사이트 404 템플릿"),
    Case("T-SITE-001-FUNC-002", "normal", {"path": "/test404/"}, {"status": 200, "h1": "Page not found"},
         given={"debug": True}, note="DEBUG 확인용 경로"),
]


@pytest.mark.func
@pytest.mark.feature("F-SITE-001")
@pytest.mark.parametrize("case", NOT_FOUND_CASES, ids=ids(NOT_FOUND_CASES))
def test_404_page(client, settings, case):
    # Given: DEBUG 설정
    settings.DEBUG = case.given["debug"]
    # When: 없는 주소 또는 확인용 주소를 연다
    resp = request(client, case.when)
    # Then: 사이트 404 화면
    assert_response(resp, case.then)


ERROR_CASES = [
    Case("T-SITE-002-FUNC-001", "normal", {"path": "/test500/"}, {"status": 200}, given={"title": "Internal server error"}),
]


@pytest.mark.func
@pytest.mark.feature("F-SITE-002")
@pytest.mark.parametrize("case", ERROR_CASES, ids=ids(ERROR_CASES))
def test_500_page(client, case):
    # Given: DEBUG 확인용 경로
    # When: 연다
    resp = request(client, case.when)
    # Then: 사이트 500 화면
    assert_response(resp, case.then)
    assert case.given["title"] in text(soup(resp).find("title"))
