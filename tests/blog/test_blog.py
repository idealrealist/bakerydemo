import pytest

from tests.factories.pages import make_blog_page
from tests.helpers.http import assert_response, request, soup, text
from tests.support.cases import Case, ids

ORDER = ["The Great Icelandic Baking Show", "Desserts with Benefits", "Bread and Circuses",
         "The Joy of (Baking) Soda", "The Greatest Thing Since Sliced Bread", "Tracking Wild Yeast"]

LIST_CASES = [
    Case("T-BLOG-001-FUNC-001", "normal", {"path": "/blog/"},
         {"status": 200, "count": {".blog-list-item": 6}, "order": ORDER}, note="발행일 역순 6개"),
]


@pytest.mark.func
@pytest.mark.feature("F-BLOG-001")
@pytest.mark.parametrize("case", LIST_CASES, ids=ids(LIST_CASES))
def test_blog_index_lists_posts_newest_first(client, case):
    # Given: 기준 데이터의 블로그 글 6개(발행일이 모두 다름)
    # When: 블로그 목록을 연다
    resp = request(client, case.when)
    # Then: 6개가 발행일 역순으로 나온다
    assert_response(resp, case.then)
    titles = [text(h) for h in soup(resp).select(".blog-list-title")]
    assert titles == case.then["order"]


TAG_LINK_CASES = [
    Case("T-BLOG-002-FUNC-001", "normal", {"path": "/blog/"},
         {"tags": ["baking", "dessert", "fermentation", "fire", "grain", "sandwich", "soda", "yeast"]}),
]


@pytest.mark.func
@pytest.mark.feature("F-BLOG-002")
@pytest.mark.parametrize("case", TAG_LINK_CASES, ids=ids(TAG_LINK_CASES))
def test_blog_index_shows_tag_links(client, case):
    # Given: 글에 붙은 태그 8종
    # When: 블로그 목록을 연다
    links = soup(request(client, case.when)).select("ul.blog-tags a")
    # Then: 태그 링크 8개가 /blog/tags/<slug> 형식으로 나온다
    assert sorted(text(a) for a in links) == case.then["tags"]
    assert {a["href"] for a in links} == {f"/blog/tags/{t}" for t in case.then["tags"]}


TAG_CASES = [
    Case("T-BLOG-003-FUNC-001", "normal", {"path": "/blog/tags/yeast/"}, {"status": 200, "count": {".blog-list-item": 3}, "contains": ["Viewing all blog posts by yeast"]}),
    Case("T-BLOG-003-FUNC-002", "normal", {"path": "/blog/tags/fermentation/"}, {"status": 200, "count": {".blog-list-item": 2}, "contains": ["Viewing all blog posts by fermentation"]}),
    Case("T-BLOG-003-FUNC-003", "normal", {"path": "/blog/tags/dessert/"}, {"status": 200, "count": {".blog-list-item": 1}, "contains": ["Viewing all blog posts by dessert"]}),
]


@pytest.mark.func
@pytest.mark.feature("F-BLOG-003")
@pytest.mark.parametrize("case", TAG_CASES, ids=ids(TAG_CASES))
def test_blog_tag_archive_filters_posts(client, case):
    # Given: 태그별 글 수 yeast 3 · fermentation 2 · dessert 1
    # When: 태그 주소를 연다
    resp = request(client, case.when)
    # Then: 그 태그 글만 나온다
    assert_response(resp, case.then)


REDIRECT_CASES = [
    Case("T-BLOG-004-FUNC-001", "missing", {"path": "/blog/tags/"}, {"status": 302, "location": "/blog/"},
         note="태그 없음 → 목록으로"),
    Case("T-BLOG-004-FUNC-002", "invalid", {"path": "/blog/tags/zzz-none/"}, {"status": 302, "location": "/blog/"},
         given={"message": 'There are no blog posts tagged with "zzz-none"'}, note="없는 태그 → 메시지와 함께 목록으로"),
]


@pytest.mark.func
@pytest.mark.feature("F-BLOG-004")
@pytest.mark.parametrize("case", REDIRECT_CASES, ids=ids(REDIRECT_CASES))
def test_blog_missing_tag_redirects_to_index(client, case):
    # Given: 태그 없음 또는 존재하지 않는 태그
    # When: 태그 주소를 연다
    resp = request(client, case.when)
    # Then: 목록으로 리다이렉트되고, 없는 태그면 안내 메시지가 보인다
    assert_response(resp, case.then)
    if "message" in case.given:
        landed = client.get(resp.headers["Location"])
        assert case.given["message"] in text(soup(landed).select_one("ul.messages"))


BAD_TAG_CASES = [
    Case("T-BLOG-005-FUNC-001", "invalid", {"path": "/blog/tags/%3Cb%3E/"}, {"status": 404}, note="정규식 [\\w-]+ 밖"),
]


@pytest.mark.func
@pytest.mark.feature("F-BLOG-005")
@pytest.mark.parametrize("case", BAD_TAG_CASES, ids=ids(BAD_TAG_CASES))
def test_blog_tag_with_invalid_characters_is_404(client, case):
    # Given: 허용하지 않는 문자가 든 태그 주소
    # When: 연다
    resp = request(client, case.when)
    # Then: 404
    assert_response(resp, case.then)


DETAIL_CASES = [
    Case("T-BLOG-006-FUNC-001", "normal", {"path": "/blog/wild-yeast/"}, {"status": 200, "h1": "Tracking Wild Yeast", "contains": ["Roberta Johnson"]}),
    Case("T-BLOG-006-FUNC-002", "normal", {"path": "/blog/bread-circuses/"}, {"status": 200, "h1": "Bread and Circuses", "contains": ["Olivia Ava"]}),
    Case("T-BLOG-006-FUNC-003", "normal", {"path": "/blog/icelandic-baking/"}, {"status": 200, "h1": "The Great Icelandic Baking Show", "contains": ["Lightnin' Hopkins"]}),
    Case("T-BLOG-006-FUNC-004", "normal", {"path": "/blog/joy-baking-soda/"}, {"status": 200, "h1": "The Joy of (Baking) Soda", "contains": ["Lightnin' Hopkins", "Roberta Johnson"]}),
    Case("T-BLOG-006-FUNC-005", "normal", {"path": "/blog/sliced-bread/"}, {"status": 200, "h1": "The Greatest Thing Since Sliced Bread", "contains": ["Roberta Johnson", "Lightnin' Hopkins"]}),
    Case("T-BLOG-006-FUNC-006", "normal", {"path": "/blog/desserts-benefits/"}, {"status": 200, "h1": "Desserts with Benefits", "contains": ["Olivia Ava", "dessert"]}),
]


@pytest.mark.func
@pytest.mark.feature("F-BLOG-006")
@pytest.mark.parametrize("case", DETAIL_CASES, ids=ids(DETAIL_CASES))
def test_blog_detail_shows_title_and_authors(client, case):
    # Given: 기준 데이터의 블로그 글
    # When: 상세를 연다
    resp = request(client, case.when)
    # Then: 제목과 작성자(태그)가 보인다
    assert_response(resp, case.then)


DRAFT_CASES = [
    Case("T-BLOG-007-FUNC-001", "permission", {"path": "/blog/test-blog-draft/"}, {"status": 404},
         given={"slug": "test-blog-draft", "tags": ["yeast"]}),
]


@pytest.mark.func
@pytest.mark.feature("F-BLOG-007")
@pytest.mark.parametrize("case", DRAFT_CASES, ids=ids(DRAFT_CASES))
def test_blog_draft_is_hidden_everywhere(client, case):
    # Given: yeast 태그가 붙은 미발행 글 1개
    make_blog_page(slug=case.given["slug"], live=False, tags=case.given["tags"])
    # When: 상세·목록·태그 목록을 연다
    resp = request(client, case.when)
    listing = soup(request(client, {"path": "/blog/"}))
    tagged = soup(request(client, {"path": "/blog/tags/yeast/"}))
    # Then: 상세 404, 목록 6개, yeast 3개 그대로
    assert_response(resp, case.then)
    assert len(listing.select(".blog-list-item")) == 6
    assert len(tagged.select(".blog-list-item")) == 3
