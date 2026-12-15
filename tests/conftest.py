"""공통 Fixture와 수집 검증 (docs/TEST_STANDARDS.md §2, §5.2).

- 테스트 DB: 세션마다 한 번 픽스처(bakerydemo.json)를 적재하고 검색 인덱스를 만든다. 실 DB(bakerydemodb)는 쓰지 않는다.
- 격리: 테스트마다 트랜잭션 롤백(pytest-django `db`), MEDIA_ROOT는 임시 폴더.
- 수집 검증: 테스트 ID 형식·사전·중복·마커 일치(V-1~V-4, V-9). 매핑 일치(V-5~V-8)는 tools/check_traceability.py.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import tempfile
from collections import Counter
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
FIXTURE_JSON = ROOT / "bakerydemo" / "base" / "fixtures" / "bakerydemo.json"
FIXTURE_MEDIA = ROOT / "bakerydemo" / "base" / "fixtures" / "media"
FEATURE_MAP = ROOT / "docs" / "feature-map.json"

BASELINE = {  # 기준 데이터 개수 (docs/FEATURE_CHECKLIST.md §1)
    "wagtailcore.Page": 31,
    "wagtailimages.Image": 37,
    "base.FormField": 5,
    "wagtailforms.FormSubmission": 1,
    "Query": 3,
}

TEST_ID = re.compile(r"^T-([A-Z]+)-(\d{3})-([A-Z]+)-(\d{3})$")
FEATURE_ID = re.compile(r"^F-([A-Z]+)-(\d{3})$")
TYPE_MARKERS = {"FUNC": "func", "INT": "int", "REG": "reg", "PERF": "perf"}

# Playwright 동기 API 안에서 Django ORM을 부르면 async 안전 검사에 걸린다(브라우저 테스트 전용 우회).
os.environ.setdefault("DJANGO_ALLOW_ASYNC_UNSAFE", "true")

_MEDIA_TMP = None


def pytest_configure(config):
    """실 미디어 보호: MEDIA_ROOT를 임시 폴더로 바꾸고 픽스처 미디어를 복사한다(어떤 저장소 접근보다 먼저)."""
    global _MEDIA_TMP
    from django.conf import settings

    _MEDIA_TMP = tempfile.mkdtemp(prefix="bakery-media-")
    shutil.copytree(FIXTURE_MEDIA, _MEDIA_TMP, dirs_exist_ok=True)
    settings.MEDIA_ROOT = _MEDIA_TMP


def pytest_unconfigure(config):
    if _MEDIA_TMP:
        shutil.rmtree(_MEDIA_TMP, ignore_errors=True)


# ------------------------------------------------------------------ 기준 데이터
def baseline_counts() -> dict:
    from django.apps import apps

    from tests.support.compat import Query

    counts = {label: apps.get_model(label).objects.count() for label in BASELINE if "." in label}
    counts["Query"] = Query.objects.count()
    return counts


def load_baseline() -> None:
    from django.core.management import call_command

    from tests.support.compat import Page, Site

    Site.objects.filter(hostname="localhost").delete()
    Page.objects.filter(title="Welcome to your new Wagtail site!").delete()
    call_command("loaddata", str(FIXTURE_JSON), verbosity=0)
    call_command("update_index", verbosity=0, stdout=open(os.devnull, "w"))
    got = baseline_counts()
    if got != BASELINE:
        raise RuntimeError(f"기준 데이터 개수가 다름 — 테스트 결과를 믿을 수 없음\n기대 {BASELINE}\n실제 {got}")


@pytest.fixture(scope="session")
def django_db_setup(django_db_setup, django_db_blocker):
    with django_db_blocker.unblock():
        load_baseline()


@pytest.fixture(autouse=True)
def _db_for_all(db):
    """모든 테스트는 트랜잭션 안에서 돈다(검색이 GET에서도 DB에 쓰기 때문)."""


@pytest.fixture
def baseline():
    return dict(BASELINE)


@pytest.fixture
def staff_client(client, django_user_model):
    user = django_user_model.objects.create_superuser("staff", "staff@example.com", "pw-for-tests-only")
    client.force_login(user)
    return client


@pytest.fixture
def frozen_now():
    """시각 고정: frozen_now("2026-12-14 08:00") — locations.is_open의 naive datetime.now()까지 고정."""
    import datetime as dt

    import time_machine

    travellers = []

    def _freeze(stamp: str):
        # naive 시각은 time-machine이 로컬 시각으로 해석하지 않으므로, 이 기계의 로컬 시간대를 붙여
        # datetime.now()(naive, 로컬)가 정확히 stamp를 돌려주게 한다.
        t = time_machine.travel(dt.datetime.strptime(stamp, "%Y-%m-%d %H:%M").astimezone(), tick=False)
        t.start()
        travellers.append(t)

    yield _freeze
    for t in travellers:
        t.stop()


# ------------------------------------------------------------------ 브라우저
@pytest.fixture(scope="session")
def chromium():
    from playwright.sync_api import sync_playwright

    with sync_playwright() as p:
        browser = p.chromium.launch()
        yield browser
        browser.close()


@pytest.fixture
def browser_page(chromium, client):
    """브라우저로 페이지를 연다: browser_page(width, path) → 그 경로가 열린 Playwright page.

    서버 스레드 없이 Django test Client를 쓴다. 문서 HTML은 테스트 스레드에서 미리 받아(같은 DB 연결·트랜잭션)
    브라우저에 넘긴다. Playwright 콜백은 다른 실행 문맥이라 DB 연결이 달라져 SQLite 잠금에 걸리므로,
    콜백에서는 DB를 쓰지 않는 정적 파일(/static/)만 Client로 응답한다. 그 밖의 요청(미디어·외부)은 막는다.
    """
    contexts = []
    origin = "http://testserver"

    def _fulfill(route, resp):
        body = b"".join(resp.streaming_content) if resp.streaming else resp.content
        route.fulfill(status=resp.status_code, headers={k: v for k, v in resp.items()}, body=body)

    def _open(width: int, path: str, height: int = 800):
        ctx = chromium.new_context(viewport={"width": width, "height": height})
        contexts.append(ctx)
        page = ctx.new_page()
        document = client.get(path)  # 테스트 스레드에서 받는다
        assert document.status_code == 200, f"{path} 문서가 200이 아님: {document.status_code}"

        def handle(route):
            url = route.request.url
            if url == origin + path:
                return _fulfill(route, document)
            if url.startswith(origin + "/static/"):
                return _fulfill(route, client.get(url[len(origin):]))
            return route.abort()

        page.route("**/*", handle)
        page.goto(origin + path)
        return page

    yield _open
    for ctx in contexts:
        ctx.close()


# ------------------------------------------------------------------ 수집 검증
def pytest_collection_modifyitems(config, items):
    errors = []
    approved = json.loads(FEATURE_MAP.read_text(encoding="utf-8"))
    domains, types = set(approved["approved_domains"]), set(approved["approved_types"])
    mapped = approved["tests"]
    seen = Counter()
    for item in items:
        where = item.nodeid
        callspec = getattr(item, "callspec", None)
        tid = callspec.id if callspec else None
        m = TEST_ID.match(tid or "")
        if not m:
            errors.append(f"{where}: parametrize ids가 테스트 ID 형식이 아님 ({tid})")
            continue
        seen[tid] += 1
        dom, _, typ, _ = m.groups()
        if dom not in domains or typ not in types:
            errors.append(f"{where}: 승인되지 않은 도메인/TYPE ({tid})")
        feats = [a for mk in item.iter_markers("feature") for a in mk.args]
        if not feats:
            errors.append(f"{where}: feature 마커 없음")
        for f in feats:
            if not FEATURE_ID.match(f):
                errors.append(f"{where}: 기능 ID 형식 위반 ({f})")
        if f"F-{m.group(1)}-{m.group(2)}" not in feats:
            errors.append(f"{where}: 테스트 ID 앞부분과 같은 기능 ID가 feature 마커에 없음 ({tid})")
        if not item.get_closest_marker(TYPE_MARKERS.get(typ, "?")):
            errors.append(f"{where}: TYPE 마커({TYPE_MARKERS.get(typ)})가 테스트 ID의 TYPE과 다름")
        if tid in mapped and set(mapped[tid]["features"]) != set(feats):
            errors.append(f"{where}: feature 마커 {sorted(feats)} ≠ feature-map.json {mapped[tid]['features']}")
    errors += [f"테스트 ID 중복: {t}" for t, n in seen.items() if n > 1]
    if errors:
        raise pytest.UsageError("테스트 수집 검증 실패\n  " + "\n  ".join(errors))
