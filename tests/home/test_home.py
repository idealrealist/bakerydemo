import pytest

from tests.helpers.http import assert_response, request, soup, text
from tests.support.cases import Case, ids

HOME_CASES = [
    Case("T-HOME-001-FUNC-001", "normal", {"path": "/"},
         {"status": 200, "h1": "Welcome to the Wagtail Bakery!",
          "contains": ["Learn more about Wagtail", "Our most excellent bread"]},
         note="체크리스트 F-HOME-001: 히어로 제목·CTA·프로모"),
]


@pytest.mark.func
@pytest.mark.feature("F-HOME-001")
@pytest.mark.parametrize("case", HOME_CASES, ids=ids(HOME_CASES))
def test_home_renders_hero_and_promo(client, case):
    # Given: 기준 데이터의 홈페이지
    # When: 홈을 연다
    resp = request(client, case.when)
    # Then: 히어로 제목·CTA·프로모가 보이고 CTA는 About으로 간다
    assert_response(resp, case.then)
    cta = soup(resp).select_one("a.hero-cta-link")
    assert cta is not None and cta["href"] == "/about/", "히어로 CTA 링크가 /about/이 아님"


SECTION_CASES = [
    Case("T-HOME-002-INT-001", "normal", {"path": "/"},
         {"sections": [(".feature-1", "Breads", "/breads/", 4),
                       (".feature-2", "Locations", "/locations/", 3),
                       (".feature-3", "Blog", "/blog/", 6)]},
         note="추천 섹션 3개 — 템플릿 slice 4·3·6, 인덱스 페이지 자식과 연계"),
]


@pytest.mark.int
@pytest.mark.feature("F-HOME-002", "F-BREAD-001", "F-LOCATION-001", "F-BLOG-001")
@pytest.mark.parametrize("case", SECTION_CASES, ids=ids(SECTION_CASES))
def test_home_featured_sections_link_to_index_children(client, case):
    # Given: 빵·매장·블로그 인덱스와 그 자식 페이지
    # When: 홈을 연다
    page = soup(request(client, case.when))
    # Then: 섹션마다 제목과, 그 인덱스 아래 상세 페이지 링크가 정해진 개수만큼 보인다
    for selector, title, prefix, n in case.then["sections"]:
        section = page.select_one(selector)
        assert text(section.find("h2")) == title, f"{selector} 제목이 {title}가 아님"
        links = {a["href"] for a in section.select("a[href]")}
        assert len(links) == n, f"{selector} 링크 {len(links)}개 ≠ 기대 {n}개"
        assert all(h.startswith(prefix) and h != prefix for h in links), f"{selector} 링크가 {prefix} 아래가 아님: {links}"
