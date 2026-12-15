# 테스트 구축 기준 (Fixture · Factory · Parameterized Testing 표준)
- 작성일: 2026-12-15
- 관련 ID: F-HOME-001 ~ F-SITE-002 (`docs/FEATURE_CHECKLIST.md`, 59개)
- 상태: 확정 (D-1~D-6 결정 반영)

이 문서는 CLAUDE.md §4.2(테스트 표준)·§4.3(ID·매핑)을 **구체적인 설계 규칙**으로 바꾼 것입니다. 충돌하면 CLAUDE.md가 우선합니다.

---

## 1. 현재 기술 스택과 공통 설계 원칙

### 1.1 확인한 스택 (2026-12-15)

| 구분 | 값 | 근거 |
|---|---|---|
| 런타임 | Python 3.10.22 · Django 4.0.10 · Wagtail 2.16.3 · DRF 3.15.1 · Pillow 9.5.0 · Willow 1.4.1 | `uv pip list` |
| Wagtail 부속 | django-treebeard 4.7.1(페이지 트리) · django-modelcluster 5.3(ParentalKey) · django-taggit 2.1.0 | `uv pip list` |
| HTML 파싱 | beautifulsoup4 4.9.3 · html5lib 1.1 (Wagtail 의존성으로 이미 있음) | `uv pip list` |
| 테스트 도구 | pytest 9.2.0 · pytest-django 4.14.0 · PyYAML 6.0.5 · time-machine 3.5.1 · pytest-playwright 0.10.0 / playwright 1.66.0 (Chromium) — 2026-12-15 설치(D-1·D-3·D-4). factory_boy·wagtail-factories는 쓰지 않음(D-2) | `uv pip install` 결과 |
| pip | `.venv`에 pip 없음. `python -m pip list`는 "No module named pip"로 실패. uv로 조회함 | 실행 결과 |
| DB | SQLite `bakerydemodb` (`settings/base.py:116-119`). pytest-django는 별도 테스트 DB를 만듦 | 코드 |
| 검색 | `wagtail.search.backends.database` (`base.py:179-181`) | 코드 |
| 시간 | `TIME_ZONE='UTC'`, `USE_TZ=True`. 그런데 `locations/models.py:186` `is_open`은 naive `datetime.now()`를 씀 | 코드 |
| 미디어 | `MEDIA_ROOT = bakerydemo/media` (`base.py:172`). 원본은 `base/fixtures/media/` | 코드 |

### 1.2 설계 원칙 — "두 스택에서 같은 테스트가 돌아야 한다"

이 테스트의 목적은 **레거시(2.16)에서 통과 → 업그레이드(8.1) 후에도 기대값을 바꾸지 않고 통과**하는 것입니다. 그래서 아래를 지킵니다.

1. **테스트 파일은 Wagtail 내부 모듈을 직접 import하지 않는다.** `wagtail.core`(≤2.16)와 `wagtail`(≥3.0)처럼 버전 경계에서 경로가 바뀌는 import는 `tests/support/compat.py` **한 곳**에만 둔다. 업그레이드할 때는 이 파일만 고친다(구현 변경 허용, 기대값 변경 금지 — CLAUDE.md §1).
2. **검증은 외부 관측만 한다.** HTTP 상태 · 리다이렉트 위치 · HTML 선택자/텍스트 · API JSON 키 구조 · DB 행 수를 본다. 모델 메서드 반환값, 템플릿 context, 쿼리 수는 보지 않는다.
3. **DB 접근은 "준비(Given)"와 "결과 개수 확인(Then)"에만 쓴다.** When은 항상 HTTP 요청(test Client) 또는 브라우저 동작이다.
4. **도구 의존을 최소화한다.** 외부 factory 라이브러리는 버전 호환 위험이 있으므로 ORM으로 만든 자체 Factory 함수를 기본으로 한다(§3, 결정 필요 D-2).

### 1.3 도구 구성 (설치 완료)

| 도구 | 용도 | 필수 여부 |
|---|---|---|
| pytest · pytest-django | 실행기, `db`·`client`·`settings` fixture, 마커 | 필수 (CLAUDE.md §4.2). pytest-django 4.14의 공식 지원 범위는 Django 5.2+이지만, Django 4.0.10에서 테스트 DB 생성·client 요청 스모크 테스트 1건 통과를 확인함 |
| PyYAML | 공유 케이스 목록 `tests/fixtures/cases/<domain>.yaml` 파싱 (매핑은 JSON으로 바뀌어 사용 안 함) | 선택 |
| time-machine | `is_open`의 `datetime.now()` 고정(F-LOCATION-004) | 필수 (D-3) |
| pytest-playwright | ☰ 메뉴·드롭다운 등 JS 동작(F-NAV-002/003) 자동 테스트. `live_server` fixture로 띄운 서버에 브라우저 접속 | 필수 (D-4) |
| factory_boy · wagtail-factories | Factory | 사용 안 함 (D-2) |

---

## 2. Fixture 설계

### 2.1 계층 구조

| 범위(scope) | Fixture | 하는 일 | 위치 |
|---|---|---|---|
| session | `django_db_setup` (재정의) | 테스트 DB를 만들고 **기준 데이터 적재 흐름**(§2.2)을 한 번 실행 | `tests/conftest.py` |
| session | `media_root` | 임시 폴더를 만들고 `base/fixtures/media/`를 복사 | `tests/conftest.py` |
| function(자동) | `_isolate_media` | `settings.MEDIA_ROOT`를 위 임시 폴더로 바꿈 → 실 미디어 보호 | `tests/conftest.py` |
| function | `db` (pytest-django 기본) | 테스트마다 트랜잭션 롤백 → 테스트 간 격리 | pytest-django |
| function | `client`, `staff_client` | 익명 클라이언트 / staff 로그인 클라이언트(F-NAV-008) | `tests/conftest.py` |
| function | `site_root` | 기본 Site의 root 페이지(HomePage, id 60) 반환. Factory의 부모 | `tests/conftest.py` |
| function | `frozen_now` | 시각 고정(파라미터: `"2026-12-14 10:00"` 등). F-LOCATION-004 전용 | `tests/conftest.py` |
| function | `baseline` | `tests/fixtures/baseline.yaml` 기준값(page 31, image 37, formfield 5, API total 30) 로드 | `tests/conftest.py` |

### 2.2 DB 초기화 — 기준 데이터 적재 흐름

`load_initial_data` 명령(`base/management/commands/load_initial_data.py:26-41`)과 같은 순서를 따르되, 명령을 그대로 부르지 않고 conftest에서 단계를 재현합니다. 명령은 `default_storage`에 미디어를 복사하므로, `MEDIA_ROOT`를 바꾼 뒤에 실행해야 합니다.

```
1. migrate (pytest-django가 자동 실행)
2. Wagtail 기본 데이터 삭제: Site(hostname='localhost'), Page(title='Welcome to your new Wagtail site!')
3. loaddata bakerydemo/base/fixtures/bakerydemo.json
4. update_index           ← 없으면 검색(F-SEARCH-*)과 API search가 빈 결과
5. 기준값 검증: page 31 · image 37 · formfield 5 · formsubmission 1 · wagtailsearch_query 3
   → 다르면 즉시 실패 (테스트 결과를 믿을 수 없으므로)
```

- **실 DB(`bakerydemodb`)를 복사해 쓰지 않습니다.** 3단계 분석 중 실 DB에 검색 기록 3행이 추가된 것처럼, 실 DB는 이미 변할 수 있습니다. 픽스처가 유일한 재현 원천입니다(픽스처와 레거시 DB의 개수가 같음을 3단계에서 확인).
- 업그레이드 후 픽스처 적재가 실패하면(모델 필드 변경) **픽스처를 고치지 않고** 먼저 보고합니다. 픽스처는 기대값의 원천입니다.

### 2.3 Wagtail 사이트·루트 페이지 규칙

- 픽스처의 Site는 `127.0.0.1:8000`, `is_default_site=True`, root=HomePage(60)입니다. test Client는 `testserver` 호스트로 요청하므로 **기본 사이트로 매칭**됩니다. 테스트에서 `HTTP_HOST`를 따로 주지 않습니다.
- 새 페이지는 반드시 트리에 붙여 만듭니다(`parent.add_child(instance=...)`). treebeard 경로(path/depth)를 직접 쓰지 않습니다.
- 페이지 URL은 하드코딩된 경로 문자열(예: `"/breads/anpan/"`)로 요청합니다. `page.url`을 기대값에 쓰지 않습니다(구현이 만든 값을 그대로 정답으로 쓰는 셈이 되기 때문).

### 2.4 상태 격리·재현성 규칙

| 위험 | 규칙 |
|---|---|
| 검색이 GET에서도 DB에 씀(`search/views.py:38-41`) | 모든 테스트는 `db` 트랜잭션 안에서만 요청. 실 DB를 쓰는 테스트는 금지 |
| 이미지 렌더 시 rendition 파일 생성 | `_isolate_media`(autouse)로 임시 폴더에만 생성 |
| 현재 시각 의존(`is_open`) | 영업 여부를 보는 테스트는 `frozen_now` 필수. 그 밖의 위치 테스트는 영업 여부 문구를 검증하지 않음 |
| API 절대 URL(`http://127.0.0.1:8000/…`) | 값 비교 금지, 키 구조와 경로 부분만 비교 |
| 캐시 | 테스트 설정에서 캐시를 locmem 또는 dummy로 둠(현재 캐시 설정 없음 — 확인 필요) |
| 실행 순서 | 테스트끼리 데이터를 넘기지 않음. 순서를 섞어 돌려도 통과해야 함 |
| 설정 | `pytest.ini`의 `DJANGO_SETTINGS_MODULE=bakerydemo.settings.dev`. DEBUG 전용 라우트(`/test404/`, `favicon`)를 쓰는 테스트는 `settings.DEBUG`를 명시적으로 고정 |

---

## 3. Factory 설계

### 3.1 방식 — ORM 기반 자체 Factory 함수 (D-2 확정)

- 위치: `tests/factories/{pages,snippets,images}.py`
- 형태: 순수 함수 `make_<대상>(**overrides) -> 인스턴스`. 모든 인자에 기본값이 있어서 인자 없이 불러도 유효한 객체가 생깁니다.
- 이유: wagtail-factories는 Wagtail 메이저 버전마다 호환 범위가 달라 2.16과 8.1 둘 다에서 돌지 않을 수 있습니다(「추측」 — 설치 전 확인 필요). 자체 함수는 `compat.py`만 고치면 됩니다.

### 3.2 도메인별 Factory와 의존성

| Factory | 기본 부모 / 의존 | 기본값 규칙 | 쓰는 기능 |
|---|---|---|---|
| `make_image(collection=None)` | Collection(기본 Root) | `base/fixtures/media/original_images/`의 작은 실제 이미지 복사본 사용. 가짜 바이트 금지(rendition 생성 시 Pillow 오류) | 모든 이미지 화면 |
| `make_people()`, `make_country()`, `make_bread_type()`, `make_ingredient()` | 없음(스니펫) | 이름에 일련번호 접미사(`Test Country 001`) — 기준 데이터와 충돌 방지 | BREAD, BLOG |
| `make_bread_page(parent=None, ...)` | 부모 기본값: BreadsIndexPage(`/breads/`, id 3). origin/type/ingredients는 인자 없으면 새로 만듦 | slug `test-bread-NNN` | F-BREAD-002(13개 이상), F-SEARCH-004(10개 초과) |
| `make_location_page(parent=None, hours=None)` | 부모: LocationsIndexPage(id 63). hours 미지정 시 월~일 08:00-18:00 7행 | 좌표는 유효한 문자열 | F-LOCATION-* |
| `make_blog_page(parent=None, tags=(), authors=())` | 부모: BlogIndexPage(id 61). authors는 People 필요 | `date_published` 기본값 고정(재현성) | F-BLOG-*, F-SEARCH-* |
| `make_gallery_page(collection=...)` | 부모: HomePage. collection 필수 | — | F-GALLERY-001 확장 |
| `make_menu_child(parent)` | 메뉴 항목 페이지 아래 `show_in_menus=True` 자식 | — | F-NAV-002 |
| `make_draft(page_factory, **kw)` | 어떤 page factory든 감싸서 `live=False` | — | F-API-009, 미발행 숨김 |

규칙:
1. **부모 페이지는 기준 데이터의 인덱스 페이지를 재사용합니다.** 새 인덱스 페이지를 만들지 않습니다(사이트 트리·메뉴가 바뀌어 다른 테스트에 영향).
2. **기준 데이터를 수정하는 Factory는 금지합니다.** 새로 만들기만 합니다. 기존 페이지의 상태를 바꿔야 하면 테스트 안에서 바꾸되 트랜잭션 롤백에 맡깁니다.
3. **의존 객체는 Factory가 알아서 만듭니다.** 테스트는 관심 있는 값만 인자로 넘깁니다.
4. 페이지 생성 후에는 `save_revision().publish()` 대신 `live=True`로 만들고, 검색 대상이면 `update_index`를 해당 객체에 대해 다시 실행하는 헬퍼(`index_page(page)`)를 거칩니다.
5. 기본 데이터 크기: Factory는 **필요한 최소 개수**만 만듭니다. 대량 데이터(13개, 11개 등)는 `make_many(factory, n)`로 만듭니다.

---

## 4. Parameterized Testing 설계

### 4.1 케이스 데이터 구조 — 한 형식으로 고정

모든 파라미터 케이스는 아래 필드를 가진 `Case`(dataclass)로 표현합니다. 위치: `tests/support/cases.py`.

| 필드 | 뜻 | 예 |
|---|---|---|
| `tid` | 테스트 ID `T-{DOMAIN}-{NNN}-{TYPE}-{NNN}` | `T-API-004-FUNC-002` |
| `kind` | `normal` / `boundary_below` / `boundary_above` / `invalid` / `missing` / `permission` | `boundary_above` |
| `given` | 준비 데이터 설명 또는 factory 인자(dict) | `{}` (기준 데이터) |
| `when` | 요청(dict: method, path, query, data) | `{"path": "/api/v2/pages/", "query": {"limit": "21"}}` |
| `then` | 기대 결과(dict: status, location, contains, count, json_keys) | `{"status": 400, "json_keys": ["message"]}` |
| `note` | 선정 근거 한 줄 | `"limit 최대 20, 직후값"` |

사용 규칙:
- `pytest.mark.parametrize("case", CASES, ids=[c.tid for c in CASES])` — **ids는 항상 테스트 ID**입니다. 테스트 리포트의 이름이 곧 ID가 됩니다.
- 기능 하나 = 테스트 함수 하나가 원칙입니다. 케이스가 늘면 **행을 추가**하고 함수를 늘리지 않습니다. Given 구조가 근본적으로 다를 때만(예: 기준 데이터 vs factory 데이터) 함수를 나눕니다.
- 케이스 목록은 테스트 파일 위쪽 상수(`CASES`)에 둡니다. 여러 파일이 같이 쓰는 목록(빵 slug 11개 등)만 `tests/fixtures/cases/<domain>.yaml`로 뺍니다.

### 4.2 분류별 케이스 작성 규칙

| 분류(kind) | 언제 넣나 | 예 (체크리스트 근거) |
|---|---|---|
| normal | 모든 기능에 1개 이상 | `/breads/anpan/` → 200 |
| boundary_below / boundary_above | 숫자·길이·시간 한계가 있는 입력 | `limit=20`→200 / `limit=21`→400 (F-API-004), 영업 07:59/08:00 (F-LOCATION-004), subject 255/256자 (F-CONTACT-005) |
| invalid | 형식이 틀린 값 | `your_email=abc`, `page=abc`, `type=foo.Bar` |
| missing | 필수 입력이 없음 | `q` 없음, 필수 폼 필드 하나씩 빼기 |
| permission | 사용자 등급별 차이 | 익명 vs staff userbar (F-NAV-008), draft 페이지 익명 404 |

### 4.3 ID 부여 규칙 (CLAUDE.md §4.3 구체화)

- 앞 `{DOMAIN}-{NNN}`은 대표 대상 기능 ID와 같게 둡니다. 예를 들어 F-API-004의 케이스는 `T-API-004-…`입니다.
- `{TYPE}`의 의미는 다음과 같습니다.
  - `FUNC`: 기능 동작 검증
  - `INT`: 여러 화면이나 데이터가 이어지는 연계 검증. 예: 폼 제출이 제출 수를 바꾸는지, 홈 추천 섹션과 인덱스 페이지의 연결
  - `REG`: 이관 전후 동일성 스냅샷. 예: API 키 구조
  - `PERF`: 측정
- 뒤 `{NNN}`은 그 기능 안에서, 그 TYPE 안에서 001부터 매깁니다. 케이스 행 하나가 테스트 ID 하나입니다.
- 「기존 버그」(B-1, B-2) 케이스는 D-5 결정에 따라 기대값을 **정상 동작(200, 서버 오류 없음)**으로 쓰고 `@pytest.mark.xfail(strict=True, reason="B-1 레거시 500 — 이관 중 수정 대상")`을 붙입니다. 통과하게 되면(XPASS) strict 때문에 실패로 알려 주며, 사람 승인 후 xfail 표시만 뗍니다. 그 밖의 버그 의심 항목은 사람이 기대값을 정하기 전까지 같은 방식으로 둡니다.

### 4.4 테스트 함수의 꼴 (Given–When–Then)

```python
@pytest.mark.func
@pytest.mark.feature("F-API-004")
@pytest.mark.parametrize("case", LIMIT_CASES, ids=[c.tid for c in LIMIT_CASES])
def test_api_pages_limit_boundaries(client, case):
    # Given: 기준 데이터(페이지 30개 공개)
    # When: limit 경계값으로 목록을 요청한다
    resp = request(client, case.when)
    # Then: 상태 코드와 응답 키가 기대와 같다
    assert_response(resp, case.then)
```

- `request()`와 `assert_response()`는 `tests/helpers/`의 공통 함수입니다. 테스트마다 assert를 직접 길게 쓰지 않습니다.
- 공통 검증 함수: `assert_status`, `assert_redirect(to)`, `assert_html(selector, text=None, count=None)`(BeautifulSoup + html5lib, 이미 설치됨), `assert_json_shape(snapshot_name)`, `assert_db_count(model_label, n)`.

---

## 5. 재사용 및 검증 규칙

### 5.1 신규 테스트 작성 순서 (재사용 우선)

1. 대상 기능 ID를 `docs/FEATURE_CHECKLIST.md`에서 확인합니다. 체크리스트에 없는 기능이면 멈추고 묻습니다.
2. **기준 데이터로 충분한지** 먼저 봅니다. 충분하면 Factory를 쓰지 않습니다.
3. 부족하면 `tests/factories/`의 **기존 Factory**를 인자만 바꿔 씁니다.
4. 기존 Factory로 안 되면 Factory를 **확장**합니다(인자 추가, 기본값 유지). 그래도 안 될 때만 새 Factory를 추가합니다. 테스트 파일 안에 데이터 생성 코드를 직접 쓰지 않습니다.
5. 검증은 `tests/helpers/`의 공통 함수를 씁니다. 없으면 helpers에 추가합니다.
6. 같은 기능의 케이스는 기존 `CASES`에 행으로 추가합니다.
7. `docs/feature-map.json`, `docs/FEATURE_MAP.md`(재생성), 체크리스트를 같은 작업 안에서 갱신하고 선별·전체 회귀를 돌립니다(CLAUDE.md §4.4).

### 5.2 하네스 자동 검증 항목

`tools/check_traceability.py`와 pytest 수집 훅(`tests/conftest.py`의 `pytest_collection_modifyitems`)이 함께 검사합니다. 하나라도 실패하면 테스트 실행 전체를 실패로 봅니다.

| No | 검증 | 방법 |
|---|---|---|
| V-1 | 모든 테스트에 `feature` 마커가 있다 | 수집 훅 |
| V-2 | 모든 테스트(파라미터 행 포함)의 id가 테스트 ID 정규식에 맞는다 | 수집 훅, `^T-[A-Z]+-\d{3}-(FUNC\|INT\|REG\|PERF)-\d{3}$` |
| V-3 | 도메인과 TYPE이 승인된 사전 안에 있다 | 수집 훅 |
| V-4 | 테스트 ID가 저장소 전체에서 중복되지 않는다 | 수집 훅 |
| V-5 | 마커의 기능 ID가 `feature-map.json`에 있고 `retired_ids`가 아니다(끊어진 참조, 삭제 ID 재사용 금지) | 스크립트 |
| V-6 | active 기능마다 테스트가 1개 이상 있다(누락) | 스크립트 |
| V-7 | `feature-map.json`의 테스트 ID가 테스트 코드와 일치한다(양방향: 코드에만 있는 ID, implemented인데 코드에 없는 ID) | 스크립트 |
| V-8 | `feature-map.json`의 code 경로가 실제 파일로 존재한다 | 스크립트 |
| V-9 | TYPE 마커(`func`/`int`/`reg`/`perf`)와 테스트 ID의 TYPE이 같다 | 수집 훅 |
| V-10 | 테스트 파일이 `wagtail`을 직접 import하지 않는다(`tests/support/compat.py` 제외) | 스크립트(grep) |
| V-11 | 기준값 검증(page 31, image 37 등)이 세션 시작 시 통과한다 | `django_db_setup` |
| V-12 | 베이스라인 태그 이후 기존 테스트의 assert·`then` 값이 바뀌지 않았다 | `git diff baseline-tests -- tests/` 검토(사람 확인). 변경이 있으면 보고 |

### 5.3 실행 명령 (설치 후)

| 목적 | 명령 |
|---|---|
| 전체 회귀 | `.\.venv\Scripts\python.exe -m pytest` |
| 기능 하나 | `.\.venv\Scripts\python.exe -m pytest -k "T-API-004"` (파라미터 id가 테스트 ID이므로 `-k`로 거름. 영향 범위 선별은 `tools\check_traceability.py --affected --git-diff <REF>`가 명령을 만들어 줌) |
| 유형별 | `.\.venv\Scripts\python.exe -m pytest -m reg` |
| 매핑 검증 | `.\.venv\Scripts\python.exe tools\check_traceability.py` |

## 6. 결정 사항

| No | 결정 | 결과 |
|---|---|---|
| D-1 | 테스트 도구 설치 | 확정 — 설치 완료 |
| D-2 | Factory 방식 | 확정 — 직접 만든 ORM 함수 |
| D-3 | 시각 고정 도구 | 확정 — time-machine |
| D-4 | JS 동작 테스트 | 확정 — pytest-playwright 자동화 |
| D-5 | B-1·B-2 검색 500 버그의 기대값 | 확정 — B안: 정상 동작(200, 오류 없음)을 기대값으로 두고, 레거시 기준점에서는 `xfail(strict=True)`. 이관 중 고쳐져 통과하면 사람 승인 후 xfail 표시만 제거(기대값은 그대로). 고치는 코드 변경은 별도 승인 |
| D-6 | `tests/support/` 추가 | 확정 — 폴더 생성, CLAUDE.md §3 반영 |
