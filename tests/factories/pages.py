"""ORM 기반 자체 Factory (docs/TEST_STANDARDS.md §3, 결정 D-2).

규칙: 기준 데이터를 수정하지 않고 새로 만들기만 한다. 부모는 기준 데이터의 인덱스 페이지를 재사용한다.
인자 없이 불러도 유효한 객체가 생기고, 테스트는 관심 있는 값만 넘긴다.
"""
from __future__ import annotations

import itertools
from datetime import date

from bakerydemo.blog.models import BlogIndexPage, BlogPage
from bakerydemo.breads.models import BreadPage, BreadsIndexPage
from bakerydemo.locations.models import LocationOperatingHours, LocationPage, LocationsIndexPage
from tests.support.compat import Page, Site, get_search_backend

_seq = itertools.count(1)


def _n() -> str:
    return f"{next(_seq):03d}"


def home_page() -> Page:
    return Site.objects.get(is_default_site=True).root_page.specific


def index_page(page) -> None:
    """검색 대상 페이지를 검색 인덱스에 반영한다(검색 백엔드 공개 API)."""
    get_search_backend().add(page)


def make_bread_page(parent=None, *, title=None, slug=None, live=True, index=True) -> BreadPage:
    n = _n()
    parent = parent or BreadsIndexPage.objects.get()
    page = BreadPage(title=title or f"Test bread {n}", slug=slug or f"test-bread-{n}", live=live)
    parent.add_child(instance=page)
    if index:
        index_page(page)
    return page


def make_location_page(parent=None, *, title=None, slug=None, live=True, hours=None) -> LocationPage:
    n = _n()
    parent = parent or LocationsIndexPage.objects.get()
    page = LocationPage(title=title or f"Test location {n}", slug=slug or f"test-location-{n}",
                        address="Test street 1,\nIceland", lat_long="64.0,-21.0", live=live)
    parent.add_child(instance=page)
    for i, (day, opening, closing) in enumerate(hours or [(d, "08:00", "18:00") for d in
                                                          ("MON", "TUES", "WED", "THUR", "FRI", "SAT", "SUN")]):
        LocationOperatingHours.objects.create(location=page, sort_order=i, day=day,
                                              opening_time=opening, closing_time=closing, closed=False)
    return page


def make_blog_page(parent=None, *, title=None, slug=None, live=True, tags=(), published=date(2019, 1, 1)) -> BlogPage:
    n = _n()
    parent = parent or BlogIndexPage.objects.get()
    page = BlogPage(title=title or f"Test blog {n}", slug=slug or f"test-blog-{n}", live=live,
                    date_published=published)
    parent.add_child(instance=page)
    if tags:
        page.tags.add(*tags)
        page.save()
    return page


def make_menu_child(parent, *, title=None, live=True) -> Page:
    """메뉴 항목 아래 show_in_menus=True 자식 페이지(드롭다운 데이터)."""
    if isinstance(parent, BreadsIndexPage):
        page = make_bread_page(parent, title=title, live=live, index=False)
    else:
        raise ValueError("메뉴 자식은 현재 빵 인덱스 아래에만 만든다")
    page.show_in_menus = True
    page.save()
    return page


def make_menu_page_under_home(*, live=False) -> Page:
    """홈 바로 아래 show_in_menus=True 페이지(기본: 미발행)."""
    n = _n()
    page = BreadsIndexPage(title=f"Test menu {n}", slug=f"test-menu-{n}", live=live, show_in_menus=True)
    home_page().add_child(instance=page)
    return page
