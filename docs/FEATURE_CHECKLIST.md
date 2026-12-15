# 기능 명세 체크리스트 (안전한 이관을 위한 기능 중심 테스트 설계)
- 작성일: 2026-12-15
- 관련 ID: F-HOME-001 ~ F-SITE-002 (총 59개, 도메인 10개)
- 상태: 초안 (사람 검토 전 — ID는 승인 후 확정)

## 0. 읽는 법

- 근거: 서브에이전트 3개(기능·흐름 / 데이터·확장성 / 보안·경계값)를 병렬로 돌려 분석한 결과를 종합했습니다. 근거는 코드 `파일:라인`, 읽기 전용 SQLite 조회, Django test Client GET 관측입니다.
- 기준 환경: `legacy-start` + CLAUDE.md 커밋(`d36facd`), Python 3.10.22, Django 4.0.10, Wagtail 2.16.3, `bakerydemo.settings.dev`(DEBUG=True), DB `bakerydemodb`.
- 표기
  - **[관측]**: 실제 요청이나 쿼리로 확인했습니다.
  - **[코드]**: 코드를 읽고 판단했습니다.
  - **「동작 미확인」**: 테스트 DB에서 처음 확인해야 합니다.
  - **「기존 버그 의심」**: 레거시에서 이미 이상하게 동작합니다. 기대값은 사람이 정합니다.
- 범위 제외: `/admin/`, `/django-admin/`.
- 기능 분해 기준: 사용자나 외부 시스템이 관측할 수 있는 동작(HTTP 상태, 렌더된 HTML, API JSON, DB 행 수)입니다. 내부 함수 단위로 나누지 않았습니다.
- 우선순위: ★ = 이관 중 깨지기 쉬운 핵심 기능입니다(버전 경계에서 API가 바뀌는 코드에 의존합니다).
- 테스트 ID(`T-…`)는 다음 단계(테스트 구축)에서 붙입니다. 아래 "케이스" 열은 parametrize 행의 후보입니다.

## 1. 기준 데이터 (DB 실측 · 픽스처와 같음)

| 항목 | 값 | 근거 |
|---|---|---|
| 페이지 | 31개(Root 1 + 사이트 30), 모두 live, draft 0, revision 0 | [관측] sqlite |
| 페이지 유형 | Home 1 · BreadsIndex 1 · Bread 11 · LocationsIndex 1 · Location 6 · BlogIndex 1 · Blog 6 · Gallery 1 · Form 1 · Standard 1 | [관측] |
| 이미지 · 문서 | 37 · 0 | [관측] |
| 폼 필드 | 5개 모두 필수: Subject(singleline), Your Name(singleline), Your Email(email), Purpose(dropdown "Comment, Question, Feedback"), Body(multiline). 기존 제출 1건 | [관측] |
| 스니펫 | People 4, FooterText 1, Country 25, BreadType 18(`'asdf'` 포함), BreadIngredient 5 | [관측] |
| 태그 | Tag 13, BlogPageTag 12. 예: yeast→3건, fermentation→2건, dessert→1건 | [관측] |
| 영업시간 | LocationPage당 7행, 총 42행 | [관측] |
| Site | `127.0.0.1:8000`, root=Home(60) | [관측] |
| 재현 원천 | `bakerydemo/base/fixtures/bakerydemo.json` 개수가 DB와 모두 같음. 이미지 37개 파일 모두 존재 | [관측] 서브에이전트(데이터) |

---

## 2. 기능 체크리스트

### HOME — 홈페이지

| ID | 기능(외부 관측 동작) | 입력 → 기대 결과 (구체 예시) | 선정 근거 |
|---|---|---|---|
| ★ F-HOME-001 | 홈 화면이 열리고 히어로·프로모·소개 섹션이 보인다 | GET `/` → 200, h1 "Welcome to the Wagtail Bakery!", hero CTA 링크 `/about/` | [관측] `base/models.py` HomePage, `templates/base/home_page.html`. 3.0에서 `wagtail.core` import 경로가 바뀌는 대표 페이지 |
| F-HOME-002 | 추천 섹션 3개가 Breads·Locations·Blog 인덱스와 그 자식 링크를 보여 준다 | GET `/` → 섹션 제목 Breads/Locations/Blog, 각 섹션 아래 자식 페이지 링크(예: `/breads/anadama-bread/`) | [관측] featured class 3개. [코드] featured_section_1/2/3 → page 3·63·61 |

### BREAD — 빵

| ID | 기능 | 입력 → 기대 결과 | 선정 근거 |
|---|---|---|---|
| ★ F-BREAD-001 | 빵 목록에 빵 11개가 링크로 나온다 | GET `/breads/` → 200, h1 "Breads", 상세 링크 11개 | [관측] |
| F-BREAD-002 | 빵 목록은 12개씩 페이지를 나눈다 | 기준 11개 → 다음 페이지 링크 없음. factory로 13개 → `?page=2`에 1개. `?page=abc`/`999` 처리는 「동작 미확인」 | [코드] `breads/models.py:197` Paginator 12 |
| ★ F-BREAD-003 | 빵 상세에 이름·원산지·종류·재료·이미지가 보인다 | 케이스 11개(slug): `anadama-bread`→h1 "Anadama" … `black-bread`→"Black bread" → 모두 200 | [관측] 11개 모두 200. [코드] `breads/models.py:104-123` |
| F-BREAD-004 | 없는 빵 주소는 404 | GET `/breads/nope/` → 404 | [관측] |
| F-BREAD-005 | 미발행 빵은 목록·상세에 보이지 않는다 | factory draft 빵(`test-bread-draft`) → 익명 GET 상세 404, `/breads/` 링크 수 11 그대로 | 「동작 미확인」 — 기준 DB에 draft 없음. 미발행 숨김(구 미정 #6) 분할 |

### LOCATION — 매장

| ID | 기능 | 입력 → 기대 결과 | 선정 근거 |
|---|---|---|---|
| F-LOCATION-001 | 매장 목록에 매장 6개가 나온다 | GET `/locations/` → 200, h1 "Locations", 링크 6개 | [관측] |
| ★ F-LOCATION-002 | 매장 상세에 주소·좌표(지도)가 보인다 | 케이스 6개: `new-york`→h1 "Hof", `london`→"Vik", `wellington`→"Selfoss", `reykjavik`, `hofn`, `akranes` → 200. 예: reykjavik 주소 "Laugavegur 36, 101 Reykjavík" | [관측] slug와 제목이 다른 것은 실데이터. 현재 값 그대로 기대값으로 씀 |
| ★ F-LOCATION-003 | 영업시간 표가 요일별로 보인다 | GET 상세 → "MON : 8 a.m. - 6 p.m.", "TUES : 8 a.m. - 8 p.m." 등 7행 | [관측] `locations/models.py:19, :180`. 시간 형식은 Django 버전에 따라 바뀔 수 있는 출력 |
| F-LOCATION-004 | 현재 시각 기준 영업 중/휴무가 표시된다 | 시각 고정: 월 10:00 → open, 월 05:00 → closed (경계: 07:59/08:00, 17:59/18:00) | [관측] "closed" 표시. [코드] `:185` is_open. 시각에 따라 달라지므로 시간 고정이 필요(테스트 방법은 사람 결정) |
| F-LOCATION-005 | 없는 매장 주소는 404 | GET `/locations/nope/` → 404 | [관측] |
| F-LOCATION-006 | 미발행 매장은 목록·상세에 보이지 않는다 | factory draft 매장 → 익명 상세 404, `/locations/` 링크 수 6 그대로 | 「동작 미확인」. 구 미정 #6 분할 |

### BLOG — 블로그

| ID | 기능 | 입력 → 기대 결과 | 선정 근거 |
|---|---|---|---|
| ★ F-BLOG-001 | 블로그 목록에 글 6개가 발행일 역순으로 나온다 | GET `/blog/` → 200, h1 "Blog", `blog-list-item` 6개 | [관측]. [코드] `blog/models.py:170-174` |
| F-BLOG-002 | 목록에 태그 링크가 나온다 | GET `/blog/` → 태그 링크 8개(baking, dessert, fermentation, fire, grain, sandwich, soda, yeast), 형식 `/blog/tags/<slug>` | [관측] DB 태그는 13개지만 목록에는 8개만 나옴(사용 중인 태그만으로 추정) |
| ★ F-BLOG-003 | 태그 주소는 그 태그 글만 보여 준다 | 케이스: `/blog/tags/yeast/`→3건, `fermentation`→2건, `dessert`→1건 | [코드] `blog/models.py:181-198` RoutablePage. Wagtail 버전 경계에서 라우팅 API가 바뀜 |
| F-BLOG-004 | 태그가 없거나 글이 없는 태그는 메시지와 함께 목록으로 보낸다 | 케이스: `/blog/tags/`, `/blog/tags/zzz-none/`, `/blog/tags/pineapple/`(글 0건) → 302 `/blog/`, 메시지 "There are no blog posts tagged with …" | [관측] `/blog/tags/`·`zzz-none` 302. pineapple은 200으로 관측됨(아래 버그 의심 B-4) |
| F-BLOG-005 | 태그에 허용하지 않는 문자가 들어가면 404 | GET `/blog/tags/<b>/` → 404 | [코드] `:182` 정규식 `[\w-]+` |
| ★ F-BLOG-006 | 블로그 상세에 제목·작성자·태그가 보인다 | 케이스 6개(slug): `wild-yeast`→h1 "Tracking Wild Yeast", 작성자 Roberta Johnson … | [관측]. [코드] `blog/models.py:95` authors, page→people 매핑 8건 |
| F-BLOG-007 | 미발행 블로그 글은 목록·태그 목록·상세에 보이지 않는다 | factory draft 글(tag yeast) → 상세 404, `/blog/` 6개, `/blog/tags/yeast/` 3건 그대로 | 「동작 미확인」. 구 미정 #6 분할 |

### GALLERY — 갤러리

| ID | 기능 | 입력 → 기대 결과 | 선정 근거 |
|---|---|---|---|
| ★ F-GALLERY-001 | 갤러리에 "Bakeries" 컬렉션 이미지 11개가 나온다 | GET `/gallery/` → 200, h1 "Gallery", `<img>` 11개 | [관측]. [코드] `gallery_tags.py:9`. 렌더할 때 rendition 파일을 생성함(Willow/Pillow 업그레이드 영향 큼) |

### SEARCH — 검색

| ID | 기능 | 입력 → 기대 결과 | 선정 근거 |
|---|---|---|---|
| F-SEARCH-001 | 모든 페이지 헤더에 검색 폼이 있다 | 아무 페이지 → `<form action="/search" method="get">` 안에 `name="q"`. GET `/search` → 301 `/search/` | [관측] `includes/header.html` |
| F-SEARCH-002 | 검색어가 없으면 빈 결과 안내가 나온다 | 케이스: `q` 없음, `q=` → 200, h1 "Search results", "You didn’t search for anything!" | [관측]. [코드] `search/views.py:16, :43-44` |
| ★ F-SEARCH-003 | 검색 결과에 빵·매장·블로그만 유형 라벨과 함께 나온다 | 케이스: `q=bread` → 200, 결과 있음. 라벨 "Blog post:"/"Location:"/"Bread". 결과 없는 단어 → 결과 없음 안내 | [관측] 200. 결과 HTML 세부는 「동작 미확인」. database 백엔드 순위는 Wagtail 버전마다 다를 수 있으므로 순서가 아니라 포함 여부로 검증 |
| F-SEARCH-004 | 결과는 10개씩 나누고 page 값이 잘못돼도 오류가 나지 않는다 | 케이스: `page=abc`→1페이지, `page=0`/`-1`/`999`→마지막 페이지, 모두 200. 결과 10개 초과 시 1/마지막/마지막+1은 「동작 미확인」 | [관측]. [코드] `views.py:47-54` |
| F-SEARCH-005 | 검색어 속 HTML은 이스케이프된다 | `q=<script>x</script>` → 200, 응답에 그대로의 `<script>x` 없음 | [관측] 보안 회귀 기준 |
| F-SEARCH-006 | 긴 검색어도 처리한다 | `q='a'*300` → 200 | [관측] 경계값 |
| F-SEARCH-007 | 검색할 때마다 검색 기록(Query)이 쌓인다 | `q=bread` 1회 → `wagtailsearch_query` 행이 1개 늘거나 hits가 +1 | [관측] (부작용으로 실 DB에 기록됨). [코드] `views.py:38-41`. Wagtail 5 이후 `contrib.search_promotions`로 옮겨져 유지 여부를 결정해야 함 |
| F-SEARCH-008 | 공백만 있는 검색어도 오류 없이 처리한다 | `q=%20` → 기대 200(빈 결과 안내). **레거시 현재값 500 AttributeError** → xfail(strict) | 「기존 버그」 B-1, D-5 B안 |
| F-SEARCH-009 | 검색 특수문자도 오류 없이 처리한다 | `q=%22` → 기대 200. **레거시 현재값 500 OperationalError** → xfail(strict). `(`, `*`, `AND`는 「동작 미확인」 | 「기존 버그」 B-2, D-5 B안 |
| F-SEARCH-010 | 미발행 페이지는 검색 결과에 나오지 않는다 | factory draft 빵 제목 "Zzdraft" → `q=Zzdraft` 결과 없음 | 「동작 미확인」. 구 미정 #6 분할 |

### CONTACT — 문의 폼

| ID | 기능 | 입력 → 기대 결과 | 선정 근거 |
|---|---|---|---|
| ★ F-CONTACT-001 | 문의 폼에 필드 5개와 CSRF 토큰이 있다 | GET `/contact-us/` → 200, h1 "Contact Us", `method="POST"`, 필드 subject·your_name·your_email·purpose(select 3개)·body, csrf | [관측] |
| ★ F-CONTACT-002 | 올바른 제출은 감사 화면을 보여 주고 제출 1건이 저장된다 | POST {subject:"Hi", your_name:"Kim", your_email:"kim@example.com", purpose:"Question", body:"Hello"} → 200, landing 템플릿, FormSubmission 1→2 | [코드] `form_page_landing.html`. 「동작 미확인」(실 DB 보호를 위해 POST 안 보냄) |
| F-CONTACT-003 | 필수 필드가 빠지면 오류를 보여 주고 저장하지 않는다 | 케이스 5개(필드 하나씩 빼기) → 200, 폼 다시 표시, 오류 문구, 제출 수 그대로 | [코드] required=True. 「동작 미확인」 |
| F-CONTACT-004 | 형식이 틀린 값은 거부한다 | 케이스: your_email=`abc`, purpose=`Other`(목록 밖) → 오류, 저장 안 함 | [코드] field_type email / dropdown. 「동작 미확인」 |
| F-CONTACT-005 | 한 줄 필드 길이 경계 | subject 255자 → 저장, 256자 → 오류(추정) | 「동작 미확인」. FormBuilder 기본 max_length 255로 추정 |
| F-CONTACT-006 | CSRF 토큰 없는 제출은 거부한다 | POST without csrf(`enforce_csrf_checks=True`) → 403 | [코드] CsrfViewMiddleware |

### API — 외부 연동 API (`/api/v2/`)

| ID | 기능 | 입력 → 기대 결과 | 선정 근거 |
|---|---|---|---|
| ★ F-API-001 | 페이지 목록 응답 구조가 유지된다 | GET `/api/v2/pages/` → 200, 최상위 `{meta{total_count}, items[]}`, total_count 30, 기본 20개, item 키 `id, meta{type, detail_url, html_url, slug, first_published_at, locale}, title`, 첫 item id 60 base.HomePage | [관측] 완료 조건 3. `detail_url`·`html_url`은 절대 URL이라 값이 아니라 키 구조로 비교 |
| ★ F-API-002 | 페이지 상세 응답 구조가 유지된다 | GET `/api/v2/pages/3/` → 200, 키 `id, meta(+parent{id, meta, title}), title`. `/pages/99999/` → 404 | [관측] |
| ★ F-API-003 | 필터·필드·검색 파라미터가 동작한다 | 케이스: `type=breads.BreadPage`→11, `type=blog.BlogPage`→6, `child_of=3`→11, `search=bread`→6, `fields=*`→meta 확장(show_in_menus, seo_title, search_description, alias_of) | [관측] |
| F-API-004 | limit·offset 경계 | 케이스: `limit=20`→200, **`limit=21`→400**, `limit=0`→200 `[]`, `limit=-1`/`x`→400, `offset=-1`→400, `offset=999`→200 `[]`, `limit=2&offset=5`→첫 id 37 | [관측] 경계 직전/직후 |
| F-API-005 | 잘못된 파라미터는 400 + `message` | 케이스: `type=foo.Bar`, `fields=body`, `foo=1` → 400, 본문에 `message` 키 | [관측] 문구는 버전마다 바뀔 수 있으므로 **상태 코드와 키만** 검증 |
| ★ F-API-006 | 이미지 목록 응답 구조가 유지된다 | GET `/api/v2/images/` → total 37, item `id, meta{type "wagtailimages.Image", detail_url, tags, download_url}, title`. `/images/1/` → 404 | [관측] |
| F-API-007 | 문서 목록은 비어 있다 | GET `/api/v2/documents/` → `{"meta":{"total_count":0},"items":[]}` | [관측] |
| F-API-008 | html_path로 페이지를 찾는다 | GET `/api/v2/pages/find/?html_path=/blog/` → 302 `…/api/v2/pages/61/` | [관측] |
| F-API-009 | 미발행 페이지는 API에 나오지 않는다 | factory로 draft 페이지 1개 → total_count 30 그대로 | 「동작 미확인」. 현재 DB에 draft 없음 |
| F-API-010 | sitemap.xml이 공개 페이지 주소를 제공한다 | GET `/sitemap.xml` → 200, `application/xml`, `<loc>` 30개(각각 `<lastmod>` 포함). factory draft 추가 시에도 30개 | [관측] 200·30개. 검색엔진이 읽는 외부 연동이라 API에 편입(구 미정 #2) |

### NAV — 내비게이션·공통 레이아웃

| ID | 기능 | 입력 → 기대 결과 | 선정 근거 |
|---|---|---|---|
| ★ F-NAV-001 | 상단 메뉴에 6개 항목이 정해진 순서로 나오고 현재 페이지가 강조된다 | 아무 페이지 → 순서 breads, locations, blog, gallery, contact-us, about. `/blog/`에서는 blog 항목에 `active` | [관측] `navigation_tags.py:32, :40`. 케이스: 6개 경로 |
| F-NAV-002 | 메뉴 자식 페이지가 있으면 드롭다운이 나온다 | 기준 데이터 → dropdown 0개. factory로 메뉴 자식 추가 → `dropdown-menu` 1개 | [관측] 0개. [코드] `:20` has_menu_children. 데이터상 비활성이라 factory 필요 |
| ★ F-NAV-003 | 좁은 화면의 ☰ 버튼이 메뉴를 열고 닫는다 | 브라우저 폭 375px → `button.navbar-toggle` 클릭 → `#main-navigation`에 `in` 클래스(표시) → 다시 클릭 → 숨김 | [코드] Bootstrap 3 collapse(`base.html:42-43`). jQuery/Bootstrap 제거로 **가장 깨지기 쉬움**. HTTP가 아니라 브라우저(Playwright)로 검증 |
| F-NAV-004 | 로고는 홈으로 간다 | 아무 페이지 → `<a href="/" class="logo">The Wagtail Bakery</a>` | [관측] |
| F-NAV-005 | 하위 페이지에 브레드크럼이 나온다 | `/blog/` → 홈 아이콘 링크 + `li.active` "Blog". `/` → 브레드크럼 없음 | [관측] `navigation_tags.py:79` |
| F-NAV-006 | 푸터에 문구와 외부 링크가 나온다 | 아무 페이지 → "Copyright The Wagtail Bakery, 2019. All rights reserved.", GitHub/Twitter/wagtail.org 링크 | [관측] FooterText 스니펫 |
| F-NAV-007 | 페이지 제목과 meta description이 나온다 | `/` → `<title>`에 "Wagtail demo bakery", `<meta name="description">`에 search_description | [관측] `includes/head.html:23` |
| F-NAV-008 | 익명 사용자에게는 편집 바(userbar)가 보이지 않는다 | 익명 GET `/` → userbar 없음. staff 로그인 → userbar 있음 | [코드] `base.html:8`. 권한별 케이스 |
| F-NAV-009 | 메뉴의 About 페이지가 열린다 | GET `/about/` → 200, h1 "About". 홈 hero CTA 링크 대상 | [관측]. 메뉴로 들어가는 화면이라 NAV에 편입(구 미정 #1) |
| F-NAV-010 | 미발행 페이지는 상단 메뉴에 나오지 않는다 | factory draft 페이지(show_in_menus=True, 홈 아래) → 메뉴 항목 6개 그대로 | 「동작 미확인」. 구 미정 #6 분할 |

---

### SITE — 사이트 공통 동작 (2026-12-15 신규 승인 도메인)

| ID | 기능 | 입력 → 기대 결과 | 선정 근거 |
|---|---|---|---|
| F-SITE-001 | 없는 주소는 404를 돌려주고 사이트 404 화면을 보여 준다 | GET `/nope-xyz/` → 404. `DEBUG=False` 고정 시 응답에 h1 "Page not found"(사이트 템플릿). DEBUG 확인용 `/test404/` → 200, h1 "Page not found" | [관측] DEBUG에서는 Django 기술 페이지가 나오므로 테스트는 `settings.DEBUG=False`로 고정. 구 미정 #3 |
| F-SITE-002 | 서버 오류 시 사이트 500 화면을 보여 준다 | DEBUG 확인용 `/test500/` → 200, title "Internal server error" | [관측] 680바이트, base.html 비상속으로 보임. 구 미정 #4 |

---

## 3. 범위 제외 · 다른 단계로 이관 (구 「도메인 미정」 처리 결과)

2026-12-15 사용자 결정(권장 조합)에 따라 처리했습니다.

| 구 미정 # | 후보 | 처리 |
|---|---|---|
| 1 | About 화면 | F-NAV-009로 편입 |
| 2 | sitemap | F-API-010으로 편입 |
| 3 · 4 | 404 · 500 화면 | 새 도메인 `SITE` 승인 → F-SITE-001 · F-SITE-002 |
| 5 | favicon (`/favicon.ico` → 302 `/static/img/bread-favicon.ico`, DEBUG 전용) | **범위 제외** — 운영에서는 등록되지 않는 개발용 라우트 |
| 6 | 미발행 페이지 숨김 | 도메인별 분할 → F-BREAD-005, F-LOCATION-006, F-BLOG-007, F-SEARCH-010, F-NAV-010 (+ 기존 F-API-009, F-API-010 케이스) |
| 7 | 설정 보안(SECRET_KEY·GOOGLE_MAP_API_KEY 하드코딩, DEBUG, ALLOWED_HOSTS='*') | **코드 리뷰 체크리스트로 이관** — 기능 테스트가 아니라 6단계(코드 리뷰)에서 `manage.py check --deploy`와 설정 검토로 확인 |

## 4. 기존 버그 의심 · 동작 미확인 (기대값 결정 필요)

| No | 지점 | 현재 동작 | 결정이 필요한 것 |
|---|---|---|---|
| B-1 | `search/views.py:16` 공백 검색어 | 500 AttributeError [관측] | 결정됨(D-5 B안): 기대값 200, 기준점에서 xfail(strict) |
| B-2 | 검색어 `"`(sqlite FTS) | 500 OperationalError [관측] | 결정됨(D-5 B안): 기대값 200, 기준점에서 xfail(strict) |
| B-3 | `\|safe` 출력: `search_results.html:29`, `form_page.html:45`, `home_page.html:34` | 편집자 입력 HTML을 그대로 출력 [코드] | 편집자 권한이 필요하므로 범위 밖으로 둘지 |
| B-4 | `/blog/tags/pineapple/`(글 0건 태그) | 200, h1이 빈 값으로 관측됨. 코드상으로는 302가 예상됨 | 실제 동작을 테스트 DB에서 재확인한 뒤 기대값 확정 |
| B-5 | `blog/models.py:189` 메시지에 태그 문자열을 그대로 삽입 | 이스케이프 여부 「동작 미확인」 | 보안 케이스 추가 여부 |
| B-6 | 검색 결과 10개 초과 페이지 경계 | 기준 데이터로 재현 불가 | factory로 데이터를 늘려 검증할지 |

## 5. 데이터 구축 흐름과 의존 관계 (테스트 공통화 설계)

**흐름**: 빈 테스트 DB(migrate) → Wagtail 기본 Site/Page 삭제 → `loaddata bakerydemo.json` → `update_index` → `MEDIA_ROOT`를 임시 폴더로 바꾸고 `base/fixtures/media` 복사 → 요청 → 관측.
- 근거: [코드] `load_initial_data.py:30-41`이 같은 순서입니다.
- 검색 인덱스는 `update_index`를 실행해야만 생깁니다.

**의존 관계** (위쪽이 바뀌면 아래쪽 테스트도 다시 돌립니다)

| 바뀌는 것 | 영향받는 기능 |
|---|---|
| 인덱스 페이지(breads/locations/blog) | F-HOME-002, F-NAV-001, F-NAV-005 |
| People 스니펫 | F-BLOG-006 |
| Tag | F-BLOG-002~004 |
| Country/BreadType/Ingredient | F-BREAD-003 |
| Collection·Image·Pillow/Willow | F-GALLERY-001, F-HOME-001, F-BREAD-003, F-API-006 |
| 검색 백엔드·인덱스 | F-SEARCH-003~009, F-API-003(search) |
| live·show_in_menus 플래그 | F-NAV-001/002, F-API-001/009, sitemap |
| `base.html`의 JS(jQuery/Bootstrap) | F-NAV-002, F-NAV-003 |
| `wagtail.core` → `wagtail` import 이동(3.0) | 거의 모든 페이지 기능(★) |

**공통화 구조 제안** (CLAUDE.md §3 경로)
- `tests/conftest.py`: `django_db_setup`에서 위 흐름을 세션마다 한 번 실행합니다. 기준 개수를 확인하는 fixture를 둡니다(page 31 / image 37 / formfield 5).
- `tests/fixtures/`: API 키 구조 스냅샷 JSON과 `baseline.yaml`(기준 개수)을 둡니다.
- `tests/factories/`: draft 페이지, 메뉴 자식, 빵 13개 이상, 결과 10개 이상 검색 데이터를 만듭니다. factory_boy/wagtail-factories는 미설치라 설치 승인이 필요합니다. 승인이 없으면 ORM `add_child` 헬퍼로 대신합니다.
- `tests/helpers/`: HTML 선택자 검증과 JSON 키 구조 비교 함수를 둡니다.

**parametrize 목록 (실데이터)**: BREAD slug 11개 · LOCATION slug 6개 (+ 요일·시간 튜플) · BLOG slug 6개, 태그 3종 · NAV 메뉴 6개 · CONTACT 필수 누락 5개, 형식 오류 2개 · API 쿼리 조합(F-API-003/004/005) · SEARCH 검색어 목록.

## 6. 커버리지 요약

| 도메인 | 기능 수 | ★ | 「동작 미확인」 포함 |
|---|---|---|---|
| HOME | 2 | 1 | 0 |
| BREAD | 5 | 2 | 2 |
| LOCATION | 6 | 2 | 1 |
| BLOG | 7 | 3 | 2 |
| GALLERY | 1 | 1 | 0 |
| SEARCH | 10 | 1 | 3 |
| CONTACT | 6 | 2 | 5 |
| API | 10 | 4 | 1 |
| NAV | 10 | 2 | 3 |
| SITE | 2 | 0 | 0 |
| **합계** | **59** | **18** | **17** |
