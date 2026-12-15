# 기능-코드-테스트 매핑 구조도 (FEATURE_MAP)
- 작성일: 자동 생성 (`tools/check_traceability.py --write-md`) — 직접 고치지 말고 `docs/feature-map.json`을 고친다
- 관련 ID: F-API-001 외 기능 59개 · 테스트 125개
- 상태: 확정 (테스트 ID는 status로 계획/구현 구분)

## 1. 읽는 법

- **Capability = 기능 ID.** 기능마다 URL → 코드(모델·뷰·템플릿·정적 파일) → 테스트 ID를 잇는다.
- 기능 ↔ 테스트는 N:M이다. 한 테스트가 여러 기능을 지키면 양쪽 표에 모두 나온다.
- 간접 영향(depends_on): A가 B에 의존하면 B의 코드가 바뀔 때 A의 테스트도 돈다.
- 공통 의존성(§3)이 바뀌면 영향 범위 조회 없이 **전체 회귀**를 돌린다.
- 조회: `.\.venv\Scripts\python.exe tools\check_traceability.py --affected --git-diff HEAD`

## 2. 기능(Capability)별 매핑

### HOME

| 기능 ID | 기능 | URL | 코드 | 테스트 ID (상태) | 간접 의존 |
|---|---|---|---|---|---|
| ★ F-HOME-001 | 홈 화면(히어로·프로모·소개) | `/` | `bakerydemo/templates/base/home_page.html` | T-HOME-001-FUNC-001 (implemented) | — |
| F-HOME-002 | 추천 섹션 3개가 인덱스·자식 링크 표시 | `/` | `bakerydemo/templates/base/home_page.html` | T-HOME-002-INT-001 (implemented) | F-BREAD-001, F-LOCATION-001, F-BLOG-001 |

### BREAD

| 기능 ID | 기능 | URL | 코드 | 테스트 ID (상태) | 간접 의존 |
|---|---|---|---|---|---|
| ★ F-BREAD-001 | 빵 목록 11개 | `/breads/` | `bakerydemo/breads/models.py`<br>`bakerydemo/breads/migrations/**`<br>`bakerydemo/templates/breads/breads_index_page.html` | T-BREAD-001-FUNC-001 (implemented)<br>T-HOME-002-INT-001 (implemented) | — |
| F-BREAD-002 | 빵 목록 12개 단위 페이지 나눔 | `/breads/?page=` | `bakerydemo/breads/models.py`<br>`bakerydemo/breads/migrations/**`<br>`bakerydemo/templates/breads/breads_index_page.html`<br>`bakerydemo/templates/includes/pagination.html` | T-BREAD-002-FUNC-001 (implemented)<br>T-BREAD-002-FUNC-002 (implemented)<br>T-BREAD-002-FUNC-003 (implemented) | — |
| ★ F-BREAD-003 | 빵 상세(원산지·종류·재료·이미지) | `/breads/<slug>/` | `bakerydemo/breads/models.py`<br>`bakerydemo/breads/migrations/**`<br>`bakerydemo/templates/breads/bread_page.html` | T-BREAD-003-FUNC-001 (implemented)<br>T-BREAD-003-FUNC-002 (implemented)<br>T-BREAD-003-FUNC-003 (implemented)<br>T-BREAD-003-FUNC-004 (implemented)<br>T-BREAD-003-FUNC-005 (implemented)<br>T-BREAD-003-FUNC-006 (implemented)<br>T-BREAD-003-FUNC-007 (implemented)<br>T-BREAD-003-FUNC-008 (implemented)<br>T-BREAD-003-FUNC-009 (implemented)<br>T-BREAD-003-FUNC-010 (implemented)<br>T-BREAD-003-FUNC-011 (implemented) | — |
| F-BREAD-004 | 없는 빵 주소 404 | `/breads/nope/` | `bakerydemo/breads/models.py`<br>`bakerydemo/breads/migrations/**` | T-BREAD-004-FUNC-001 (implemented) | — |
| F-BREAD-005 | 미발행 빵 숨김 | `/breads/`<br>`/breads/<slug>/` | `bakerydemo/breads/models.py`<br>`bakerydemo/breads/migrations/**`<br>`bakerydemo/templates/breads/breads_index_page.html` | T-BREAD-005-FUNC-001 (implemented) | — |

### LOCATION

| 기능 ID | 기능 | URL | 코드 | 테스트 ID (상태) | 간접 의존 |
|---|---|---|---|---|---|
| F-LOCATION-001 | 매장 목록 6개 | `/locations/` | `bakerydemo/locations/models.py`<br>`bakerydemo/locations/choices.py`<br>`bakerydemo/locations/migrations/**`<br>`bakerydemo/templates/locations/locations_index_page.html` | T-HOME-002-INT-001 (implemented)<br>T-LOCATION-001-FUNC-001 (implemented) | — |
| ★ F-LOCATION-002 | 매장 상세(주소·좌표) | `/locations/<slug>/` | `bakerydemo/locations/models.py`<br>`bakerydemo/locations/choices.py`<br>`bakerydemo/locations/migrations/**`<br>`bakerydemo/templates/locations/location_page.html` | T-LOCATION-002-FUNC-001 (implemented)<br>T-LOCATION-002-FUNC-002 (implemented)<br>T-LOCATION-002-FUNC-003 (implemented)<br>T-LOCATION-002-FUNC-004 (implemented)<br>T-LOCATION-002-FUNC-005 (implemented)<br>T-LOCATION-002-FUNC-006 (implemented) | — |
| ★ F-LOCATION-003 | 요일별 영업시간 표 | `/locations/<slug>/` | `bakerydemo/locations/models.py`<br>`bakerydemo/locations/choices.py`<br>`bakerydemo/locations/migrations/**`<br>`bakerydemo/templates/locations/location_page.html` | T-LOCATION-003-FUNC-001 (implemented)<br>T-LOCATION-003-FUNC-002 (implemented) | — |
| F-LOCATION-004 | 현재 영업 중/휴무 표시(시각 고정) | `/locations/<slug>/` | `bakerydemo/locations/models.py`<br>`bakerydemo/locations/choices.py`<br>`bakerydemo/locations/migrations/**`<br>`bakerydemo/templates/locations/location_page.html` | T-LOCATION-004-FUNC-001 (implemented)<br>T-LOCATION-004-FUNC-002 (implemented)<br>T-LOCATION-004-FUNC-003 (implemented)<br>T-LOCATION-004-FUNC-004 (implemented) | — |
| F-LOCATION-005 | 없는 매장 주소 404 | `/locations/nope/` | `bakerydemo/locations/models.py`<br>`bakerydemo/locations/choices.py`<br>`bakerydemo/locations/migrations/**` | T-LOCATION-005-FUNC-001 (implemented) | — |
| F-LOCATION-006 | 미발행 매장 숨김 | `/locations/`<br>`/locations/<slug>/` | `bakerydemo/locations/models.py`<br>`bakerydemo/locations/choices.py`<br>`bakerydemo/locations/migrations/**`<br>`bakerydemo/templates/locations/locations_index_page.html` | T-LOCATION-006-FUNC-001 (implemented) | — |

### BLOG

| 기능 ID | 기능 | URL | 코드 | 테스트 ID (상태) | 간접 의존 |
|---|---|---|---|---|---|
| ★ F-BLOG-001 | 블로그 목록 6개(발행일 역순) | `/blog/` | `bakerydemo/blog/models.py`<br>`bakerydemo/blog/migrations/**`<br>`bakerydemo/templates/blog/blog_index_page.html`<br>`bakerydemo/templates/base/include/header-index.html` | T-BLOG-001-FUNC-001 (implemented)<br>T-HOME-002-INT-001 (implemented) | — |
| F-BLOG-002 | 목록의 태그 링크 | `/blog/` | `bakerydemo/blog/models.py`<br>`bakerydemo/blog/migrations/**`<br>`bakerydemo/templates/blog/blog_index_page.html` | T-BLOG-002-FUNC-001 (implemented) | — |
| ★ F-BLOG-003 | 태그별 글 목록 | `/blog/tags/<tag>/` | `bakerydemo/blog/models.py`<br>`bakerydemo/blog/migrations/**`<br>`bakerydemo/templates/blog/blog_index_page.html` | T-BLOG-003-FUNC-001 (implemented)<br>T-BLOG-003-FUNC-002 (implemented)<br>T-BLOG-003-FUNC-003 (implemented) | — |
| F-BLOG-004 | 태그 없음·글 없는 태그 → 메시지와 리다이렉트 | `/blog/tags/`<br>`/blog/tags/<none>/` | `bakerydemo/blog/models.py`<br>`bakerydemo/blog/migrations/**` | T-BLOG-004-FUNC-001 (implemented)<br>T-BLOG-004-FUNC-002 (implemented) | — |
| F-BLOG-005 | 허용 안 되는 태그 문자 404 | `/blog/tags/<b>/` | `bakerydemo/blog/models.py`<br>`bakerydemo/blog/migrations/**` | T-BLOG-005-FUNC-001 (implemented) | — |
| ★ F-BLOG-006 | 블로그 상세(제목·작성자·태그) | `/blog/<slug>/` | `bakerydemo/blog/models.py`<br>`bakerydemo/blog/migrations/**`<br>`bakerydemo/templates/blog/blog_page.html`<br>`bakerydemo/templates/base/include/header-hero.html` | T-BLOG-006-FUNC-001 (implemented)<br>T-BLOG-006-FUNC-002 (implemented)<br>T-BLOG-006-FUNC-003 (implemented)<br>T-BLOG-006-FUNC-004 (implemented)<br>T-BLOG-006-FUNC-005 (implemented)<br>T-BLOG-006-FUNC-006 (implemented) | — |
| F-BLOG-007 | 미발행 블로그 글 숨김 | `/blog/`<br>`/blog/tags/<tag>/`<br>`/blog/<slug>/` | `bakerydemo/blog/models.py`<br>`bakerydemo/blog/migrations/**`<br>`bakerydemo/templates/blog/blog_index_page.html` | T-BLOG-007-FUNC-001 (implemented) | — |

### GALLERY

| 기능 ID | 기능 | URL | 코드 | 테스트 ID (상태) | 간접 의존 |
|---|---|---|---|---|---|
| ★ F-GALLERY-001 | 갤러리 이미지 11개 | `/gallery/` | `bakerydemo/base/templatetags/gallery_tags.py`<br>`bakerydemo/templates/base/gallery_page.html`<br>`bakerydemo/templates/tags/gallery.html`<br>`bakerydemo/templates/base/include/header-hero.html` | T-GALLERY-001-FUNC-001 (implemented) | — |

### SEARCH

| 기능 ID | 기능 | URL | 코드 | 테스트 ID (상태) | 간접 의존 |
|---|---|---|---|---|---|
| F-SEARCH-001 | 헤더 검색 폼 | `/search` | `bakerydemo/templates/search/search_box.html` | T-SEARCH-001-FUNC-001 (implemented)<br>T-SEARCH-001-FUNC-002 (implemented) | — |
| F-SEARCH-002 | 검색어 없음 안내 | `/search/`<br>`/search/?q=` | `bakerydemo/search/views.py`<br>`bakerydemo/templates/search/search_results.html` | T-SEARCH-002-FUNC-001 (implemented)<br>T-SEARCH-002-FUNC-002 (implemented) | — |
| ★ F-SEARCH-003 | 빵·매장·블로그 검색 결과 | `/search/?q=bread` | `bakerydemo/search/views.py`<br>`bakerydemo/templates/search/search_results.html` | T-SEARCH-003-FUNC-001 (implemented)<br>T-SEARCH-003-FUNC-002 (implemented)<br>T-SEARCH-003-FUNC-003 (implemented) | F-BREAD-003, F-LOCATION-002, F-BLOG-006 |
| F-SEARCH-004 | 10개 단위 결과·page 값 처리 | `/search/?q=&page=` | `bakerydemo/search/views.py`<br>`bakerydemo/templates/search/search_results.html` | T-SEARCH-004-FUNC-001 (implemented)<br>T-SEARCH-004-FUNC-002 (implemented)<br>T-SEARCH-004-FUNC-003 (implemented)<br>T-SEARCH-004-FUNC-004 (implemented) | — |
| F-SEARCH-005 | 검색어 HTML 이스케이프 | `/search/?q=<script>` | `bakerydemo/search/views.py`<br>`bakerydemo/templates/search/search_results.html` | T-SEARCH-005-FUNC-001 (implemented) | — |
| F-SEARCH-006 | 긴 검색어 처리 | `/search/?q=a*300` | `bakerydemo/search/views.py`<br>`bakerydemo/templates/search/search_results.html` | T-SEARCH-006-FUNC-001 (implemented) | — |
| F-SEARCH-007 | 검색 기록(Query) 누적 | `/search/?q=bread` | `bakerydemo/search/views.py`<br>`bakerydemo/templates/search/search_results.html` | T-SEARCH-007-INT-001 (implemented) | — |
| F-SEARCH-008 | 공백 검색어 오류 없음(B-1, xfail) | `/search/?q=%20` | `bakerydemo/search/views.py`<br>`bakerydemo/templates/search/search_results.html` | T-SEARCH-008-FUNC-001 (implemented) | — |
| F-SEARCH-009 | 특수문자 검색어 오류 없음(B-2, xfail) | `/search/?q=%22` | `bakerydemo/search/views.py`<br>`bakerydemo/templates/search/search_results.html` | T-SEARCH-009-FUNC-001 (implemented) | — |
| F-SEARCH-010 | 미발행 페이지 검색 제외 | `/search/?q=` | `bakerydemo/search/views.py`<br>`bakerydemo/templates/search/search_results.html` | T-SEARCH-010-FUNC-001 (implemented) | — |

### CONTACT

| 기능 ID | 기능 | URL | 코드 | 테스트 ID (상태) | 간접 의존 |
|---|---|---|---|---|---|
| ★ F-CONTACT-001 | 문의 폼 5개 필드·CSRF | `/contact-us/` | `bakerydemo/templates/base/form_page.html`<br>`bakerydemo/templates/base/include/header-hero.html` | T-CONTACT-001-FUNC-001 (implemented) | — |
| ★ F-CONTACT-002 | 올바른 제출 → 감사 화면·제출 1건 저장 | `POST /contact-us/` | `bakerydemo/templates/base/form_page.html`<br>`bakerydemo/templates/base/include/header-hero.html`<br>`bakerydemo/templates/base/form_page_landing.html` | T-CONTACT-002-INT-001 (implemented) | — |
| F-CONTACT-003 | 필수 필드 누락 거부 | `POST /contact-us/` | `bakerydemo/templates/base/form_page.html`<br>`bakerydemo/templates/base/include/header-hero.html` | T-CONTACT-003-FUNC-001 (implemented)<br>T-CONTACT-003-FUNC-002 (implemented)<br>T-CONTACT-003-FUNC-003 (implemented)<br>T-CONTACT-003-FUNC-004 (implemented)<br>T-CONTACT-003-FUNC-005 (implemented) | — |
| F-CONTACT-004 | 형식 오류 거부 | `POST /contact-us/` | `bakerydemo/templates/base/form_page.html`<br>`bakerydemo/templates/base/include/header-hero.html` | T-CONTACT-004-FUNC-001 (implemented)<br>T-CONTACT-004-FUNC-002 (implemented) | — |
| F-CONTACT-005 | 한 줄 필드 길이 경계 | `POST /contact-us/` | `bakerydemo/templates/base/form_page.html`<br>`bakerydemo/templates/base/include/header-hero.html` | T-CONTACT-005-FUNC-001 (implemented)<br>T-CONTACT-005-FUNC-002 (implemented) | — |
| F-CONTACT-006 | CSRF 없는 제출 403 | `POST /contact-us/` | `bakerydemo/templates/base/form_page.html`<br>`bakerydemo/templates/base/include/header-hero.html` | T-CONTACT-006-FUNC-001 (implemented) | — |

### API

| 기능 ID | 기능 | URL | 코드 | 테스트 ID (상태) | 간접 의존 |
|---|---|---|---|---|---|
| ★ F-API-001 | 페이지 목록 응답 구조 | `/api/v2/pages/` | `bakerydemo/api.py` | T-API-001-REG-001 (implemented) | — |
| ★ F-API-002 | 페이지 상세 응답 구조 | `/api/v2/pages/<id>/` | `bakerydemo/api.py` | T-API-002-REG-001 (implemented)<br>T-API-002-REG-002 (implemented) | — |
| ★ F-API-003 | type·child_of·search·fields 파라미터 | `/api/v2/pages/?type=…` | `bakerydemo/api.py` | T-API-003-FUNC-001 (implemented)<br>T-API-003-FUNC-002 (implemented)<br>T-API-003-FUNC-003 (implemented)<br>T-API-003-FUNC-004 (implemented)<br>T-API-003-FUNC-005 (implemented) | — |
| F-API-004 | limit·offset 경계 | `/api/v2/pages/?limit=…` | `bakerydemo/api.py` | T-API-004-FUNC-001 (implemented)<br>T-API-004-FUNC-002 (implemented)<br>T-API-004-FUNC-003 (implemented)<br>T-API-004-FUNC-004 (implemented)<br>T-API-004-FUNC-005 (implemented)<br>T-API-004-FUNC-006 (implemented)<br>T-API-004-FUNC-007 (implemented)<br>T-API-004-FUNC-008 (implemented) | — |
| F-API-005 | 잘못된 파라미터 400 | `/api/v2/pages/?foo=1` | `bakerydemo/api.py` | T-API-005-FUNC-001 (implemented)<br>T-API-005-FUNC-002 (implemented)<br>T-API-005-FUNC-003 (implemented) | — |
| ★ F-API-006 | 이미지 목록 응답 구조 | `/api/v2/images/` | `bakerydemo/api.py` | T-API-006-REG-001 (implemented)<br>T-API-006-REG-002 (implemented) | — |
| F-API-007 | 문서 목록 비어 있음 | `/api/v2/documents/` | `bakerydemo/api.py` | T-API-007-FUNC-001 (implemented) | — |
| F-API-008 | html_path로 페이지 찾기 | `/api/v2/pages/find/` | `bakerydemo/api.py` | T-API-008-FUNC-001 (implemented) | — |
| F-API-009 | 미발행 페이지 API 제외 | `/api/v2/pages/` | `bakerydemo/api.py` | T-API-009-FUNC-001 (implemented) | — |
| F-API-010 | sitemap.xml 공개 페이지 30개 | `/sitemap.xml` | `bakerydemo/urls.py` | T-API-009-FUNC-001 (implemented)<br>T-API-010-REG-001 (implemented) | — |

### NAV

| 기능 ID | 기능 | URL | 코드 | 테스트 ID (상태) | 간접 의존 |
|---|---|---|---|---|---|
| ★ F-NAV-001 | 상단 메뉴 6개·순서·active | `(모든 페이지)` | `bakerydemo/templates/tags/top_menu.html` | T-NAV-001-FUNC-001 (implemented)<br>T-NAV-001-FUNC-002 (implemented)<br>T-NAV-001-FUNC-003 (implemented)<br>T-NAV-001-FUNC-004 (implemented)<br>T-NAV-001-FUNC-005 (implemented)<br>T-NAV-001-FUNC-006 (implemented) | — |
| F-NAV-002 | 메뉴 자식 드롭다운 | `(모든 페이지)` | `bakerydemo/templates/tags/top_menu_children.html`<br>`bakerydemo/static/js/bootstrap.min.js` | T-NAV-002-FUNC-001 (implemented)<br>T-NAV-002-FUNC-002 (implemented) | — |
| ★ F-NAV-003 | ☰ 모바일 메뉴 열고 닫기(브라우저) | `(모든 페이지, 375px)` | `bakerydemo/static/js/bootstrap.min.js`<br>`bakerydemo/static/js/jquery-1.12.4.min.js` | T-NAV-003-FUNC-001 (implemented) | — |
| F-NAV-004 | 로고 → 홈 | `(모든 페이지)` | `bakerydemo/templates/includes/header.html` | T-NAV-004-FUNC-001 (implemented) | — |
| F-NAV-005 | 브레드크럼 | `/blog/`<br>`/` | `bakerydemo/templates/tags/breadcrumbs.html` | T-NAV-005-FUNC-001 (implemented)<br>T-NAV-005-FUNC-002 (implemented) | — |
| F-NAV-006 | 푸터 문구·외부 링크 | `(모든 페이지)` | `bakerydemo/templates/includes/footer.html`<br>`bakerydemo/templates/base/include/footer_text.html` | T-NAV-006-FUNC-001 (implemented) | — |
| F-NAV-007 | title·meta description | `/` | `bakerydemo/templates/includes/head.html` | T-NAV-007-FUNC-001 (implemented) | — |
| F-NAV-008 | 익명에게 userbar 숨김·staff에게 표시 | `/` | `bakerydemo/templates/base.html` | T-NAV-008-FUNC-001 (implemented)<br>T-NAV-008-FUNC-002 (implemented) | — |
| F-NAV-009 | About 페이지 | `/about/` | `bakerydemo/templates/base/standard_page.html`<br>`bakerydemo/templates/base/include/header.html` | T-NAV-009-FUNC-001 (implemented) | — |
| F-NAV-010 | 미발행 페이지 메뉴 제외 | `(모든 페이지)` | `bakerydemo/templates/tags/top_menu.html` | T-NAV-010-FUNC-001 (implemented) | — |

### SITE

| 기능 ID | 기능 | URL | 코드 | 테스트 ID (상태) | 간접 의존 |
|---|---|---|---|---|---|
| F-SITE-001 | 없는 주소 404·사이트 404 화면 | `/nope-xyz/`<br>`/test404/` | `bakerydemo/templates/404.html` | T-SITE-001-FUNC-001 (implemented)<br>T-SITE-001-FUNC-002 (implemented) | — |
| F-SITE-002 | 사이트 500 화면 | `/test500/` | `bakerydemo/templates/500.html` | T-SITE-002-FUNC-001 (implemented) | — |

## 3. 공통 의존성 — 변경 시 전체 회귀

여러 기능에 공통 영향 — 하나라도 바뀌면 전체 회귀

- `bakerydemo/settings/**`
- `bakerydemo/urls.py`
- `bakerydemo/wsgi.py`
- `bakerydemo/__init__.py`
- `bakerydemo/base/models.py`
- `bakerydemo/base/blocks.py`
- `bakerydemo/base/wagtail_hooks.py`
- `bakerydemo/base/migrations/**`
- `bakerydemo/base/fixtures/**`
- `bakerydemo/base/management/**`
- `bakerydemo/base/templatetags/navigation_tags.py`
- `bakerydemo/templates/base.html`
- `bakerydemo/templates/includes/head.html`
- `bakerydemo/templates/includes/header.html`
- `bakerydemo/templates/includes/footer.html`
- `bakerydemo/templates/includes/messages.html`
- `bakerydemo/templates/blocks/**`
- `bakerydemo/static/**`
- `requirements.txt`
- `requirements/**`
- `runtime.txt`
- `manage.py`
- `pytest.ini`
- `tests/__init__.py`
- `tests/*/__init__.py`
- `tests/conftest.py`
- `tests/support/**`
- `tests/helpers/**`
- `tests/factories/**`
- `tests/fixtures/**`

## 4. 무시 경로 — 테스트를 트리거하지 않음

- `docs/**`
- `*.md`
- `CLAUDE.md`
- `.claude/**`
- `tools/**` — 검증 도구 자체 — 바뀌면 check_traceability만 다시 실행
- `.gitignore`
- `.gitattributes`
- `.dockerignore`
- `.travis.yml`
- `.gitpod.yml`
- `.gitpod.dockerfile`
- `Dockerfile`
- `docker-compose.yml`
- `docker-entrypoint.sh`
- `Procfile`
- `app.json`
- `stellar.yaml`
- `Vagrantfile`
- `vagrant/**`
- `setup.cfg`
- `LICENSE`
- `bakerydemo/templates/tags/sidebar_menu.html` — 어떤 템플릿에서도 include되지 않음(미사용)
- `bakerydemo/templates/tags/table_of_contents_menu.html` — 어떤 템플릿에서도 include되지 않음(미사용)

## 5. 테스트별 매핑 (역방향)

| 테스트 ID | TYPE | 대상 기능 | 파일 | 상태 | 비고 |
|---|---|---|---|---|---|
| T-API-001-REG-001 | REG | F-API-001 | `tests/api/test_api.py` | implemented |  |
| T-API-002-REG-001 | REG | F-API-002 | `tests/api/test_api.py` | implemented |  |
| T-API-002-REG-002 | REG | F-API-002 | `tests/api/test_api.py` | implemented |  |
| T-API-003-FUNC-001 | FUNC | F-API-003 | `tests/api/test_api.py` | implemented |  |
| T-API-003-FUNC-002 | FUNC | F-API-003 | `tests/api/test_api.py` | implemented |  |
| T-API-003-FUNC-003 | FUNC | F-API-003 | `tests/api/test_api.py` | implemented |  |
| T-API-003-FUNC-004 | FUNC | F-API-003 | `tests/api/test_api.py` | implemented |  |
| T-API-003-FUNC-005 | FUNC | F-API-003 | `tests/api/test_api.py` | implemented |  |
| T-API-004-FUNC-001 | FUNC | F-API-004 | `tests/api/test_api.py` | implemented |  |
| T-API-004-FUNC-002 | FUNC | F-API-004 | `tests/api/test_api.py` | implemented |  |
| T-API-004-FUNC-003 | FUNC | F-API-004 | `tests/api/test_api.py` | implemented |  |
| T-API-004-FUNC-004 | FUNC | F-API-004 | `tests/api/test_api.py` | implemented |  |
| T-API-004-FUNC-005 | FUNC | F-API-004 | `tests/api/test_api.py` | implemented |  |
| T-API-004-FUNC-006 | FUNC | F-API-004 | `tests/api/test_api.py` | implemented |  |
| T-API-004-FUNC-007 | FUNC | F-API-004 | `tests/api/test_api.py` | implemented |  |
| T-API-004-FUNC-008 | FUNC | F-API-004 | `tests/api/test_api.py` | implemented |  |
| T-API-005-FUNC-001 | FUNC | F-API-005 | `tests/api/test_api.py` | implemented |  |
| T-API-005-FUNC-002 | FUNC | F-API-005 | `tests/api/test_api.py` | implemented |  |
| T-API-005-FUNC-003 | FUNC | F-API-005 | `tests/api/test_api.py` | implemented |  |
| T-API-006-REG-001 | REG | F-API-006 | `tests/api/test_api.py` | implemented |  |
| T-API-006-REG-002 | REG | F-API-006 | `tests/api/test_api.py` | implemented |  |
| T-API-007-FUNC-001 | FUNC | F-API-007 | `tests/api/test_api.py` | implemented |  |
| T-API-008-FUNC-001 | FUNC | F-API-008 | `tests/api/test_api.py` | implemented |  |
| T-API-009-FUNC-001 | FUNC | F-API-009, F-API-010 | `tests/api/test_api.py` | implemented |  |
| T-API-010-REG-001 | REG | F-API-010 | `tests/api/test_api.py` | implemented |  |
| T-BLOG-001-FUNC-001 | FUNC | F-BLOG-001 | `tests/blog/test_blog.py` | implemented |  |
| T-BLOG-002-FUNC-001 | FUNC | F-BLOG-002 | `tests/blog/test_blog.py` | implemented |  |
| T-BLOG-003-FUNC-001 | FUNC | F-BLOG-003 | `tests/blog/test_blog.py` | implemented |  |
| T-BLOG-003-FUNC-002 | FUNC | F-BLOG-003 | `tests/blog/test_blog.py` | implemented |  |
| T-BLOG-003-FUNC-003 | FUNC | F-BLOG-003 | `tests/blog/test_blog.py` | implemented |  |
| T-BLOG-004-FUNC-001 | FUNC | F-BLOG-004 | `tests/blog/test_blog.py` | implemented |  |
| T-BLOG-004-FUNC-002 | FUNC | F-BLOG-004 | `tests/blog/test_blog.py` | implemented |  |
| T-BLOG-005-FUNC-001 | FUNC | F-BLOG-005 | `tests/blog/test_blog.py` | implemented |  |
| T-BLOG-006-FUNC-001 | FUNC | F-BLOG-006 | `tests/blog/test_blog.py` | implemented |  |
| T-BLOG-006-FUNC-002 | FUNC | F-BLOG-006 | `tests/blog/test_blog.py` | implemented |  |
| T-BLOG-006-FUNC-003 | FUNC | F-BLOG-006 | `tests/blog/test_blog.py` | implemented |  |
| T-BLOG-006-FUNC-004 | FUNC | F-BLOG-006 | `tests/blog/test_blog.py` | implemented |  |
| T-BLOG-006-FUNC-005 | FUNC | F-BLOG-006 | `tests/blog/test_blog.py` | implemented |  |
| T-BLOG-006-FUNC-006 | FUNC | F-BLOG-006 | `tests/blog/test_blog.py` | implemented |  |
| T-BLOG-007-FUNC-001 | FUNC | F-BLOG-007 | `tests/blog/test_blog.py` | implemented |  |
| T-BREAD-001-FUNC-001 | FUNC | F-BREAD-001 | `tests/bread/test_bread.py` | implemented |  |
| T-BREAD-002-FUNC-001 | FUNC | F-BREAD-002 | `tests/bread/test_bread.py` | implemented |  |
| T-BREAD-002-FUNC-002 | FUNC | F-BREAD-002 | `tests/bread/test_bread.py` | implemented |  |
| T-BREAD-002-FUNC-003 | FUNC | F-BREAD-002 | `tests/bread/test_bread.py` | implemented |  |
| T-BREAD-003-FUNC-001 | FUNC | F-BREAD-003 | `tests/bread/test_bread.py` | implemented |  |
| T-BREAD-003-FUNC-002 | FUNC | F-BREAD-003 | `tests/bread/test_bread.py` | implemented |  |
| T-BREAD-003-FUNC-003 | FUNC | F-BREAD-003 | `tests/bread/test_bread.py` | implemented |  |
| T-BREAD-003-FUNC-004 | FUNC | F-BREAD-003 | `tests/bread/test_bread.py` | implemented |  |
| T-BREAD-003-FUNC-005 | FUNC | F-BREAD-003 | `tests/bread/test_bread.py` | implemented |  |
| T-BREAD-003-FUNC-006 | FUNC | F-BREAD-003 | `tests/bread/test_bread.py` | implemented |  |
| T-BREAD-003-FUNC-007 | FUNC | F-BREAD-003 | `tests/bread/test_bread.py` | implemented |  |
| T-BREAD-003-FUNC-008 | FUNC | F-BREAD-003 | `tests/bread/test_bread.py` | implemented |  |
| T-BREAD-003-FUNC-009 | FUNC | F-BREAD-003 | `tests/bread/test_bread.py` | implemented |  |
| T-BREAD-003-FUNC-010 | FUNC | F-BREAD-003 | `tests/bread/test_bread.py` | implemented |  |
| T-BREAD-003-FUNC-011 | FUNC | F-BREAD-003 | `tests/bread/test_bread.py` | implemented |  |
| T-BREAD-004-FUNC-001 | FUNC | F-BREAD-004 | `tests/bread/test_bread.py` | implemented |  |
| T-BREAD-005-FUNC-001 | FUNC | F-BREAD-005 | `tests/bread/test_bread.py` | implemented |  |
| T-CONTACT-001-FUNC-001 | FUNC | F-CONTACT-001 | `tests/contact/test_contact.py` | implemented |  |
| T-CONTACT-002-INT-001 | INT | F-CONTACT-002 | `tests/contact/test_contact.py` | implemented |  |
| T-CONTACT-003-FUNC-001 | FUNC | F-CONTACT-003 | `tests/contact/test_contact.py` | implemented |  |
| T-CONTACT-003-FUNC-002 | FUNC | F-CONTACT-003 | `tests/contact/test_contact.py` | implemented |  |
| T-CONTACT-003-FUNC-003 | FUNC | F-CONTACT-003 | `tests/contact/test_contact.py` | implemented |  |
| T-CONTACT-003-FUNC-004 | FUNC | F-CONTACT-003 | `tests/contact/test_contact.py` | implemented |  |
| T-CONTACT-003-FUNC-005 | FUNC | F-CONTACT-003 | `tests/contact/test_contact.py` | implemented |  |
| T-CONTACT-004-FUNC-001 | FUNC | F-CONTACT-004 | `tests/contact/test_contact.py` | implemented |  |
| T-CONTACT-004-FUNC-002 | FUNC | F-CONTACT-004 | `tests/contact/test_contact.py` | implemented |  |
| T-CONTACT-005-FUNC-001 | FUNC | F-CONTACT-005 | `tests/contact/test_contact.py` | implemented |  |
| T-CONTACT-005-FUNC-002 | FUNC | F-CONTACT-005 | `tests/contact/test_contact.py` | implemented |  |
| T-CONTACT-006-FUNC-001 | FUNC | F-CONTACT-006 | `tests/contact/test_contact.py` | implemented |  |
| T-GALLERY-001-FUNC-001 | FUNC | F-GALLERY-001 | `tests/gallery/test_gallery.py` | implemented |  |
| T-HOME-001-FUNC-001 | FUNC | F-HOME-001 | `tests/home/test_home.py` | implemented |  |
| T-HOME-002-INT-001 | INT | F-HOME-002, F-BREAD-001, F-LOCATION-001, F-BLOG-001 | `tests/home/test_home.py` | implemented |  |
| T-LOCATION-001-FUNC-001 | FUNC | F-LOCATION-001 | `tests/location/test_location.py` | implemented |  |
| T-LOCATION-002-FUNC-001 | FUNC | F-LOCATION-002 | `tests/location/test_location.py` | implemented |  |
| T-LOCATION-002-FUNC-002 | FUNC | F-LOCATION-002 | `tests/location/test_location.py` | implemented |  |
| T-LOCATION-002-FUNC-003 | FUNC | F-LOCATION-002 | `tests/location/test_location.py` | implemented |  |
| T-LOCATION-002-FUNC-004 | FUNC | F-LOCATION-002 | `tests/location/test_location.py` | implemented |  |
| T-LOCATION-002-FUNC-005 | FUNC | F-LOCATION-002 | `tests/location/test_location.py` | implemented |  |
| T-LOCATION-002-FUNC-006 | FUNC | F-LOCATION-002 | `tests/location/test_location.py` | implemented |  |
| T-LOCATION-003-FUNC-001 | FUNC | F-LOCATION-003 | `tests/location/test_location.py` | implemented |  |
| T-LOCATION-003-FUNC-002 | FUNC | F-LOCATION-003 | `tests/location/test_location.py` | implemented |  |
| T-LOCATION-004-FUNC-001 | FUNC | F-LOCATION-004 | `tests/location/test_location.py` | implemented |  |
| T-LOCATION-004-FUNC-002 | FUNC | F-LOCATION-004 | `tests/location/test_location.py` | implemented |  |
| T-LOCATION-004-FUNC-003 | FUNC | F-LOCATION-004 | `tests/location/test_location.py` | implemented |  |
| T-LOCATION-004-FUNC-004 | FUNC | F-LOCATION-004 | `tests/location/test_location.py` | implemented |  |
| T-LOCATION-005-FUNC-001 | FUNC | F-LOCATION-005 | `tests/location/test_location.py` | implemented |  |
| T-LOCATION-006-FUNC-001 | FUNC | F-LOCATION-006 | `tests/location/test_location.py` | implemented |  |
| T-NAV-001-FUNC-001 | FUNC | F-NAV-001 | `tests/nav/test_nav.py` | implemented |  |
| T-NAV-001-FUNC-002 | FUNC | F-NAV-001 | `tests/nav/test_nav.py` | implemented |  |
| T-NAV-001-FUNC-003 | FUNC | F-NAV-001 | `tests/nav/test_nav.py` | implemented |  |
| T-NAV-001-FUNC-004 | FUNC | F-NAV-001 | `tests/nav/test_nav.py` | implemented |  |
| T-NAV-001-FUNC-005 | FUNC | F-NAV-001 | `tests/nav/test_nav.py` | implemented |  |
| T-NAV-001-FUNC-006 | FUNC | F-NAV-001 | `tests/nav/test_nav.py` | implemented |  |
| T-NAV-002-FUNC-001 | FUNC | F-NAV-002 | `tests/nav/test_nav.py` | implemented | HTTP: 드롭다운 마크업 존재(factory 메뉴 자식) |
| T-NAV-002-FUNC-002 | FUNC | F-NAV-002 | `tests/nav/test_nav_browser.py` | implemented | 브라우저: 드롭다운 클릭 시 열림 |
| T-NAV-003-FUNC-001 | FUNC | F-NAV-003 | `tests/nav/test_nav_browser.py` | implemented |  |
| T-NAV-004-FUNC-001 | FUNC | F-NAV-004 | `tests/nav/test_nav.py` | implemented |  |
| T-NAV-005-FUNC-001 | FUNC | F-NAV-005 | `tests/nav/test_nav.py` | implemented |  |
| T-NAV-005-FUNC-002 | FUNC | F-NAV-005 | `tests/nav/test_nav.py` | implemented |  |
| T-NAV-006-FUNC-001 | FUNC | F-NAV-006 | `tests/nav/test_nav.py` | implemented |  |
| T-NAV-007-FUNC-001 | FUNC | F-NAV-007 | `tests/nav/test_nav.py` | implemented |  |
| T-NAV-008-FUNC-001 | FUNC | F-NAV-008 | `tests/nav/test_nav.py` | implemented |  |
| T-NAV-008-FUNC-002 | FUNC | F-NAV-008 | `tests/nav/test_nav.py` | implemented |  |
| T-NAV-009-FUNC-001 | FUNC | F-NAV-009 | `tests/nav/test_nav.py` | implemented |  |
| T-NAV-010-FUNC-001 | FUNC | F-NAV-010 | `tests/nav/test_nav.py` | implemented |  |
| T-SEARCH-001-FUNC-001 | FUNC | F-SEARCH-001 | `tests/search/test_search.py` | implemented |  |
| T-SEARCH-001-FUNC-002 | FUNC | F-SEARCH-001 | `tests/search/test_search.py` | implemented |  |
| T-SEARCH-002-FUNC-001 | FUNC | F-SEARCH-002 | `tests/search/test_search.py` | implemented |  |
| T-SEARCH-002-FUNC-002 | FUNC | F-SEARCH-002 | `tests/search/test_search.py` | implemented |  |
| T-SEARCH-003-FUNC-001 | FUNC | F-SEARCH-003 | `tests/search/test_search.py` | implemented |  |
| T-SEARCH-003-FUNC-002 | FUNC | F-SEARCH-003 | `tests/search/test_search.py` | implemented |  |
| T-SEARCH-003-FUNC-003 | FUNC | F-SEARCH-003 | `tests/search/test_search.py` | implemented |  |
| T-SEARCH-004-FUNC-001 | FUNC | F-SEARCH-004 | `tests/search/test_search.py` | implemented |  |
| T-SEARCH-004-FUNC-002 | FUNC | F-SEARCH-004 | `tests/search/test_search.py` | implemented |  |
| T-SEARCH-004-FUNC-003 | FUNC | F-SEARCH-004 | `tests/search/test_search.py` | implemented |  |
| T-SEARCH-004-FUNC-004 | FUNC | F-SEARCH-004 | `tests/search/test_search.py` | implemented |  |
| T-SEARCH-005-FUNC-001 | FUNC | F-SEARCH-005 | `tests/search/test_search.py` | implemented |  |
| T-SEARCH-006-FUNC-001 | FUNC | F-SEARCH-006 | `tests/search/test_search.py` | implemented |  |
| T-SEARCH-007-INT-001 | INT | F-SEARCH-007 | `tests/search/test_search.py` | implemented |  |
| T-SEARCH-008-FUNC-001 | FUNC | F-SEARCH-008 | `tests/search/test_search.py` | implemented |  |
| T-SEARCH-009-FUNC-001 | FUNC | F-SEARCH-009 | `tests/search/test_search.py` | implemented |  |
| T-SEARCH-010-FUNC-001 | FUNC | F-SEARCH-010 | `tests/search/test_search.py` | implemented |  |
| T-SITE-001-FUNC-001 | FUNC | F-SITE-001 | `tests/site/test_site.py` | implemented |  |
| T-SITE-001-FUNC-002 | FUNC | F-SITE-001 | `tests/site/test_site.py` | implemented |  |
| T-SITE-002-FUNC-001 | FUNC | F-SITE-002 | `tests/site/test_site.py` | implemented |  |

## 6. 삭제된 ID (재사용 금지)

- (없음)

## 7. Frozen Checks (검증 방화벽)

- 기준점 커밋(`baseline-tests` 태그) 때 사람 승인 후 `--freeze`를 실행하면 `docs/frozen-checks.lock.json`에 `tests/**/*.py`(`tests/support/compat.py` 제외)·`tests/fixtures/**`의 해시와 테스트 ID 목록이 잠긴다.
- 이후 잠긴 파일이 바뀌거나 테스트 ID가 사라지면 검증이 실패한다 → 기대값(Assertion) 임의 수정을 기계적으로 막는다.
- 잠금을 풀거나 다시 만드는 것은 사람 승인 사항이다. 새 테스트 **추가**는 잠금에 걸리지 않는다(새 파일).
