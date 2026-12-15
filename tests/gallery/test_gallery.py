import pytest

from tests.helpers.http import assert_response, request
from tests.support.cases import Case, ids

CASES = [
    Case("T-GALLERY-001-FUNC-001", "normal", {"path": "/gallery/"},
         {"status": 200, "h1": "Gallery", "count": {"figure.gallery-figure img": 11}},
         note="Bakeries 컬렉션 이미지 11개 — 렌더할 때 썸네일(rendition)을 만든다"),
]


@pytest.mark.func
@pytest.mark.feature("F-GALLERY-001")
@pytest.mark.parametrize("case", CASES, ids=ids(CASES))
def test_gallery_shows_collection_images(client, case):
    # Given: Bakeries 컬렉션 이미지 11개(원본 파일은 임시 MEDIA_ROOT)
    # When: 갤러리를 연다
    resp = request(client, case.when)
    # Then: 이미지 11개가 보인다
    assert_response(resp, case.then)
