# 현대화 수정 워크플로우 ROADMAP
- 작성일: 2026-12-15
- 관련 ID: F-HOME-001 ~ F-SITE-002 전체 59개 (`docs/feature-map.json`)
- 상태: 확정 (D-R1~D-R6 2026-12-15 승인 · D-R3 전제 정정 필요 — §5 주석)

> 이 문서는 9단계(단계적 수정-리뷰)의 **작업 범위 원본**입니다. `code-review` 스킬의 R1(범위·스펙 준수)은 이 문서의 Phase별 「변경 범위」를 기준으로 판정합니다. 규칙(기대값 수정 금지, 매핑 동기화, 커밋 권한 등)은 CLAUDE.md §4·§6에 있으며 여기 다시 적지 않습니다.

---

## 1. 목적과 완료 조건 (두괄식)

**목적**: 2022-04 레거시 `bakerydemo`(Python 3.10 · Django 4.0 · Wagtail 2.16)를 **Python 3.12 · Django 6 · Wagtail 8.1**로 옮기면서, 유저가 보는 화면·외부 API·데이터를 이관 전과 똑같이 유지한다.

| # | 완료 조건 | 정량 기준 | 확인 방법 |
|---|---|---|---|
| C-1 | 대상 스택에서 구동 | `.venv312`에서 Python 3.12.16 · Django 6.0.x · Wagtail 8.1.x, `manage.py check` 오류 0 · 새 deprecation 경고 0 | `uv pip list`, `check` 출력 |
| C-2 | 유저 기능·화면 동작 유지 | 기능 59개의 테스트 전부 통과(B-1·B-2 xfail 제외 또는 승인된 XPASS 처리), ☰ 모바일 메뉴·드롭다운 브라우저 테스트(T-NAV-002-FUNC-002, T-NAV-003-FUNC-001) 통과 | `python -m pytest` 요약 줄 |
| C-3 | API·데이터 정합성 | `/api/v2/pages/` 키 구조가 기준 스냅샷과 같고 `total_count` 30. 이관한 실DB에서 page 31 · image 37 · formfield 5 · formsubmission 1 · 검색 기록 3 | REG 테스트(T-API-001/002/006-REG-001, T-API-010-REG-001), 전후 개수 비교표(§4) |
| C-4 | 보안 취약점 해소 | 대상 환경 의존성의 알려진 취약점 0건(`pip-audit`), jQuery 1.12.4·bootstrap.js 3.3.7 파일과 참조 0건 | `pip-audit` 출력, `Grep` |
| C-5 | 기준점·결과 커밋 | `baseline-tests` 태그(레거시에서 테스트 통과 + Frozen 잠금) → Phase별 PASS 커밋 → 최종 커밋·태그(`modernized` 제안) | `git log`, `git ls-remote --tags` |

**범위 제외**: `/admin/`·`/django-admin/`의 화면·기능 검증. 단, 관리자 전용 코드라도 **앱 기동을 막는 것**(예: 삭제된 `wagtail.contrib.modeladmin` import)은 기동에 필요한 최소 치환만 한다(D-R3).

---

## 2. 현황 · 근본 원인 · 변경 경계

### 2.1 4대 문제의 근본 원인

| 문제 | 근본 원인 (근거) | 기술적 제약 |
|---|---|---|
| P1 보안 취약점 100건+ | 지원 종료 버전에 고정: Pillow 9.5.0, Django 4.0.10(2023-04 지원 종료), Wagtail 2.16(지원 종료). `requirements/production.txt`는 더 오래됨: `elasticsearch==5.5.3`, `boto3==1.9.189`, `psycopg2<3`, `whitenoise<5.1`, `django-storages<1.9` | Pillow를 올리려면 Willow·Wagtail이 같이 올라가야 함. Python 3.12용 Pillow 9.5 휠은 없음(「추측」 — Phase 1에서 확인) |
| P2 묶인 의존성 사슬 | `requirements/base.txt`: `Django>=4.0,<4.1`, `wagtail>=2.16,<2.17`, `wagtailfontawesome<1.2`, `django-debug-toolbar<4`. Wagtail 각 버전은 Django·Python 지원 범위가 정해져 있어 **하나만 올릴 수 없음** ([Wagtail 호환표](https://docs.wagtail.org/en/stable/releases/upgrading.html#compatible-django-python-versions)) | Wagtail 2.16은 Python 3.10까지. Python 3.12는 Wagtail 5.2 이상부터. 따라서 **Python 전환과 Wagtail 상향은 분리할 수 없음** |
| P3 지원 종료 JS | `templates/base.html:42-43`이 `js/jquery-1.12.4.min.js`, `js/bootstrap.min.js`(3.3.7)를 로드. `includes/head.html:46-47`이 IE 전용 html5shiv·respond를 로드. 사용처는 Bootstrap collapse(☰)·dropdown 두 가지뿐(3단계 분석) | CSS(`bootstrap.min.css` 3.x 클래스)와 마크업(`navbar-toggle`, `data-toggle`)이 JS와 묶여 있음 |
| P4 테스트 부재 | 원본에 테스트 0개. 5단계(테스트 구축)는 **아직 미구현** — 매핑의 테스트 ID 60개가 전부 `planned` | 테스트 없이 Phase를 시작하면 `code-review` 게이트가 「확인 불가」로 NEEDS_FIX를 냄 → **Phase 0이 선행 필수** |

### 2.2 코드에 남은 대상 버전 비호환 지점 (Grep 실측)

| 영역 | 위치 | 대상 버전에서 바뀐 점 | 근거 문서 |
|---|---|---|---|
| `wagtail.core` import | `base/blocks.py:3`, `base/models.py:16-17`, `blog/models.py:14-15`, `breads/models.py:10-11`, `locations/models.py:9,11`, `search/views.py:5`, `urls.py:9`, `settings/base.py:60` | 3.0에서 `wagtail`로 이동, 5.0에서 옛 경로 삭제 | Wagtail 3.0·5.0 릴리스 노트 |
| 패널 클래스 | `StreamFieldPanel`·`ImageChooserPanel`·`SnippetChooserPanel`(`base`·`blog`·`breads`·`locations` models) | 3.0에서 `FieldPanel`로 통합, 5.0 삭제. **관리자 전용이지만 import 오류로 기동 실패** | Wagtail 3.0 노트 |
| StreamField | `body` 필드(base·blog·breads·locations) | 4.0~ `use_json_field=True` 필요 → **스키마 마이그레이션 발생**(데이터 내용 보존) | Wagtail 4.0·5.0 노트 |
| 검색 기록 | `search/views.py:6` `wagtail.search.models.Query` | 5.0에서 `wagtail.contrib.search_promotions`로 이동 → F-SEARCH-007 영향 | Wagtail 5.0 노트 |
| modeladmin | `base/wagtail_hooks.py:1-72`, `settings/base.py:57` | 6.0에서 코어에서 제거(외부 패키지 `wagtail-modeladmin` 또는 snippet ViewSet) | Wagtail 6.0 노트 |
| wagtailfontawesome | `settings/base.py:65` | `pkg_resources` 사용(실행 시 경고 관측), 관리자 아이콘 전용 | Python 3.12·setuptools 문서 |
| RoutablePage | `blog/models.py:133, 181-182` `@route(r'^tags/…')` | 정규식 route 유지 여부 확인 필요(F-BLOG-003~005) | Wagtail routable_page 문서 |
| 설정 | `settings/base.py:152` `USE_L10N`, `production.py:92,101,110` `STATICFILES_STORAGE`/`DEFAULT_FILE_STORAGE` | Django 5.0에서 삭제 → `STORAGES` | Django deprecation 타임라인 |
| 시간 | `locations/models.py:186` naive `datetime.now()` | 동작 유지 대상(F-LOCATION-004). 바꾸지 않음 | — |

### 2.3 변경 경계

| 구분 | 대상 |
|---|---|
| **바꿔도 됨** (Phase 범위 안에서) | `requirements/*.txt`, `runtime.txt`, `settings/*.py`, 각 앱 `models.py`·`views.py`·`api.py`·`urls.py`의 import·API 치환, 새 마이그레이션 **추가**, `templates/**`·`static/**`(Phase 3), `tests/support/compat.py`(TEST_STANDARDS §1.2 — 버전 import만) |
| **절대 바꾸지 않음** | 기존 테스트의 기대값·`then`·`xfail` 표시, `tests/fixtures/**` 스냅샷, `docs/frozen-checks.lock.json`, 픽스처 `bakerydemo/base/fixtures/bakerydemo.json`, **기존 마이그레이션 파일**(수정·삭제 금지, 추가만), 실데이터의 행 내용(page·image·snippet·form) |
| **최소 치환만** | 관리자 전용 코드(`wagtail_hooks.py`, `*_panels`): 기동에 필요한 import·클래스 치환까지만. 관리자 기능 추가·개선 금지 |
| **보호 대상 데이터** | `bakerydemodb`, `bakerydemo/media/` — 직접 이관하지 않고 **복사본**으로만 리허설, 최종 이관 전 백업 필수 |

"원본 데이터 스키마"의 해석: Wagtail·Django 상향은 프레임워크 테이블과 StreamField 컬럼에 **마이그레이션을 반드시 만든다**. 그래서 이 로드맵은 "스키마 무변경"이 아니라 **"프레임워크가 요구하는 마이그레이션 외의 스키마 변경 금지 + 데이터 행 내용·개수 보존"**으로 정의합니다. 이 해석은 D-R1에서 승인이 필요합니다.

---

## 3. 단계별 수정 워크플로우

### Phase 구조 개요

```
Phase 0 (선행 · 게이트 전제)  테스트 구현 → 레거시 통과 → baseline-tests 태그 + Frozen 잠금 + DB 백업
   │
Phase 1  .venv312 생성 · 의존성 해결            (앱 코드 무변경)
   │
Phase 2  백엔드 호환성 수정 — LTS 경유 4개 hop     2-1 W5.2/D4.2 → 2-2 W6.3/D5.1 → 2-3 W7.x/D5.2 → 2-4 W8.1/D6.0
   │
Phase 3  구형 JS 제거 · UI 동작 보존
   │
Phase 4  전체 회귀 · 실데이터 이관 리허설 · 전후 비교 · 최종 커밋
```

- 각 Phase(및 Phase 2의 hop마다)는 끝날 때 `code-review` 게이트(CLAUDE.md §6)를 통과해야 다음으로 갑니다.
- 공통 명령 표기: `PY312` = `.\.venv312\Scripts\python.exe`, `PY310` = `.\.venv\Scripts\python.exe`, `CT` = `tools\check_traceability.py`.

---

### Phase 0 — 선행: 테스트 기준점 확보 (9단계 게이트의 전제)

이 Phase는 요청하신 4단계에 들어가지 않는 **선행 조건**입니다. 이것이 없으면 Phase 1~4의 모든 리뷰가 「확인 불가」가 됩니다.

| 항목 | 내용 |
|---|---|
| ① 목적·선행 조건 | 레거시 동작을 테스트로 고정. 선행: `harness-ready` 태그(`5da9b53`) |
| ② 범위 | `tests/**`, `pytest.ini`, `docs/feature-map.json`(status를 implemented로) — 앱 코드 무변경 |
| ③ 보존 기능 | 기능 59개 전부(★ 18개 우선) |
| ④ ID·명령 | 테스트 ID 125개(계획 60개 + 파라미터 행마다 ID 분리로 65개 추가, `docs/FEATURE_MAP.md` §5). `PY310 -m pytest` → `PY310 CT` (경고에서 「미구현」 0개 목표) |
| ⑤ 방법 | `docs/TEST_STANDARDS.md` 그대로. 픽스처 적재 흐름(§2.2), 자체 Factory, Case 구조, `compat.py`. API 키 구조 스냅샷을 `tests/fixtures/`에 저장 |
| ⑥ 실패 규칙 | 레거시에서 실패하는 회귀 테스트는 테스트·앱 둘 다 고치지 않고 사람에게 묻기(B-1·B-2만 xfail strict) |
| ⑦ 완료·게이트 | 전체 통과 → **DB 백업**(`..\.tools\state\bakerydemodb.bak-baseline`) → 사람 승인 후 `PY310 CT --freeze` → 커밋 → `baseline-tests` 태그. 게이트: `code-review`(단계 `0 baseline`, REF `harness-ready`) |

---

### Phase 1 — Python 3.12 가상환경과 의존성 해결

| 항목 | 내용 |
|---|---|
| **① 목적·선행 조건** | 대상 스택이 설치 가능한지 먼저 증명하고, hop별 의존성 조합을 확정한다. 선행: `baseline-tests` 태그 존재, `docs/frozen-checks.lock.json` 존재, DB 백업 파일 존재(`Test-Path`로 확인) |
| **② 해결 대상·범위** | P1·P2. 변경: `.venv312/`(git 무시), `requirements/base.txt`, `requirements/production.txt`, `runtime.txt`, (새) `requirements/dev.txt`(pytest 등 테스트 도구 분리). **앱 코드·테스트 무변경** |
| **③ 보존 기능** | 레거시 `.venv`는 그대로 → 레거시 전체 테스트가 계속 통과해야 함(이관 중 비교 기준) |
| **④ ID·명령** | 대상: 전 기능(`requirements` 변경은 `common` → 전체 회귀). `PY310 -m pytest`(레거시 재확인), `PY310 CT --affected --git-diff baseline-tests` → "전체 회귀: 예" 확인 |
| **⑤ 작업 방법** | 1) [Wagtail 호환표](https://docs.wagtail.org/en/stable/releases/upgrading.html#compatible-django-python-versions)로 hop 조합 확정(아래 표, 「추측」 칸을 공식 표로 교체). 2) `uv venv .venv312 --python ..\.tools\python\cpython-3.12.16-windows-x86_64-none\python.exe`. 3) hop 2-1 조합을 `uv pip install`. 4) 최종(2-4) 조합은 설치하지 않고 `uv pip compile`로 **해결 가능성만** 확인. 5) `pip-audit`(2단계 리포트 추천)로 최종 조합 취약점 점검. MCP: Context7로 버전별 문서 조회(설치 승인 시) |
| **⑥ 선별·실패 규칙** | 의존성 해결 실패 → 충돌 패키지와 요구 범위를 표로 보고(임의 포크·핀 우회 금지). `wagtailfontawesome`·`elasticsearch 5` 등 대상과 공존 불가 패키지는 제거 후보로 보고하고 D-R3·D-R4 결정을 따른다 |
| **⑦ 완료·게이트** | hop 2-1 조합 설치 완료, 최종 조합 `uv pip compile` 성공, `pip-audit` 결과 기록, 레거시 테스트 통과 유지. 게이트: `code-review`(단계 `1 deps`, REF `baseline-tests`, 인터프리터 `PY310`) |

hop 조합 계획 (호환 범위는 공식 표로 Phase 1에서 확정):

| hop | Wagtail | Django | Python | 비고 |
|---|---|---|---|---|
| 2-1 | 5.2 LTS | 4.2 LTS | 3.12 | Python 3.12 최초 지원 조합 |
| 2-2 | 6.3 LTS | 5.1 | 3.12 | modeladmin 제거 대응 「추측」 |
| 2-3 | 7.x LTS | 5.2 LTS | 3.12 | 「추측」 |
| 2-4 | 8.1 | 6.0 | 3.12 | 목표 |

---

### Phase 2 — 백엔드 설정·모델·뷰 호환성 수정 (hop마다 반복)

| 항목 | 내용 |
|---|---|
| **① 목적·선행 조건** | 각 hop에서 앱이 기동하고 전 기능 테스트가 기대값 그대로 통과하게 만든다. 선행: 직전 hop(또는 Phase 1) `code-review` PASS 커밋, 테스트 DB 적재 성공 |
| **② 해결 대상·범위** | §2.2 표 전부. 변경 허용: `settings/*.py`, `urls.py`, `api.py`, `*/models.py`(import·패널·StreamField 인자), `search/views.py`, `base/wagtail_hooks.py`(최소 치환), **새 마이그레이션 추가**, `tests/support/compat.py`. 템플릿·정적 파일 무변경 |
| **③ 보존 기능** | 59개 전부. 특히 ★: F-HOME-001, F-BREAD-001/003, F-LOCATION-002/003, F-BLOG-001/003/006, F-GALLERY-001(Pillow·rendition), F-SEARCH-003, F-CONTACT-001/002, F-API-001/002/003/006 |
| **④ ID·명령** | `settings`·`base/models.py`·`urls.py`가 `common`이므로 대부분 전체 회귀. 매 수정 후 `PY312 CT` → `PY312 CT --affected --git-diff <hop 시작 REF>` → 출력된 pytest 명령 → hop 끝에 `PY312 -m pytest` + `PY312 -W default::DeprecationWarning manage.py check` |
| **⑤ 작업 방법** | hop마다: 1) 해당 버전 **업그레이드 노트의 "Upgrade considerations"**를 먼저 읽고 바뀔 항목을 표로 만든다([릴리스 노트](https://docs.wagtail.org/en/stable/releases/index.html), [Django deprecation](https://docs.djangoproject.com/en/dev/internals/deprecation/)). 2) `upgrade-wagtail` 스킬(설치 승인 시)로 순서 점검 — 단 "커밋·테스트 수정" 지시는 무시(CLAUDE.md §5.3). 3) import·패널 치환 → `makemigrations`(새 파일만) → `migrate`(테스트 DB). 4) 검색 기록(F-SEARCH-007)은 hop 2-1에서 `wagtail.contrib.search_promotions` 이동과 데이터 이전 방식을 문서로 확인. 5) 경고를 0으로 만든 뒤 다음 hop |
| **⑥ 선별·실패 규칙** | 실패 시: 실패 테스트 ID → `docs/FEATURE_MAP.md`의 코드 경로 → diff에서 해당 파일 변경 확인 → 원인 수정 → 같은 선별 명령 재실행 → hop 끝 전체 회귀. **영향이 불확실하거나 매핑에 없는 파일이 바뀌면 전체 회귀**. 2회 시도 후에도 실패하면 멈추고 보고(테스트·기대값 수정 금지). **픽스처 적재 자체가 실패하면** 픽스처를 고치지 않고 즉시 보고(D-R2) |
| **⑦ 완료·게이트** | hop마다: 전체 회귀 통과(xfail 제외), `check` 오류 0, 새 경고 0, `CT` 오류 0. 게이트: hop마다 `code-review`(단계 `2-N`, REF hop 시작 커밋, 인터프리터 `PY312`) → PASS 후 사람 요청 시 커밋 |

---

### Phase 3 — 구형 프런트엔드 JS 제거 및 UI 동작 보존

| 항목 | 내용 |
|---|---|
| **① 목적·선행 조건** | jQuery 1.12.4·bootstrap.js 3.3.7·IE 전용 스크립트를 없애면서 ☰·드롭다운 동작과 화면을 그대로 둔다. 선행: Phase 2 hop 2-4 PASS, 브라우저 테스트(T-NAV-002-FUNC-002, T-NAV-003-FUNC-001) **레거시 JS에서 통과 상태**, Playwright 기준 스크린샷 확보 |
| **② 해결 대상·범위** | P3. 변경: `templates/base.html`, `templates/includes/head.html`, `templates/includes/header.html`, `templates/tags/top_menu*.html`, `static/js/**`, (필요 시) `static/css/main.css`. 파이썬 코드 무변경 |
| **③ 보존 기능** | F-NAV-001~010(특히 ★ F-NAV-001, F-NAV-003), F-NAV-008(userbar), F-HOME-001(레이아웃), 전 페이지 공통 레이아웃 |
| **④ ID·명령** | `base.html`·`static/**`·`includes/*`는 `common` → 전체 회귀. 핵심: `PY312 -m pytest tests/nav/test_nav_browser.py` 먼저, 이어서 `PY312 -m pytest` |
| **⑤ 작업 방법** | **권장안(D-R5)**: Bootstrap 3 **CSS는 유지**하고, JS 두 기능(collapse·dropdown)만 의존성 없는 작은 스크립트(`static/js/nav.js`)로 대체 → 마크업·클래스 변경 최소화, 화면 차이 0 목표. 대안: Bootstrap 5 전면 이관([BS5 migration](https://getbootstrap.com/docs/5.3/migration/)) — 템플릿 클래스 대량 변경. html5shiv·respond는 IE 전용이라 제거. MCP: **Playwright MCP**로 375px·1280px 화면을 이관 전후 비교 |
| **⑥ 선별·실패 규칙** | 브라우저 테스트 실패 → DOM 상태(`aria-expanded`, 표시 클래스) 비교로 원인 추적 → 수정 → 브라우저 테스트 재실행 → 전체 회귀. 스크린샷 차이가 생기면 차이 위치를 보고하고 사람 판단(허용 여부)을 받는다 |
| **⑦ 완료·게이트** | jQuery·bootstrap.js·html5shiv·respond 파일과 참조 0건(`Grep`), 브라우저 테스트·전체 회귀 통과, 스크린샷 비교 결과 기록. 게이트: `code-review`(단계 `3 frontend`, REF Phase 2 PASS 커밋) — R3 항목 필수 |

---

### Phase 4 — 전체 회귀 · 데이터 이관 리허설 · 전후 비교 · 최종 커밋

| 항목 | 내용 |
|---|---|
| **① 목적·선행 조건** | 완료 조건 C-1~C-5를 한꺼번에 증명한다. 선행: Phase 3 PASS, 실DB 백업(`..\.tools\state\bakerydemodb.bak-premigrate`) |
| **② 해결 대상·범위** | 코드 변경 없음(검증·기록만). 실데이터 이관: **복사본** `bakerydemodb`에 `PY312 manage.py migrate` 리허설 → 성공 시 사람 승인 후 원본에 적용 |
| **③ 보존 기능** | 59개 전부 + 데이터 개수(page 31, image 37, formfield 5, formsubmission 1, 검색 기록 3) |
| **④ ID·명령** | `PY312 CT`(오류 0, Frozen 위반 0) → `PY312 -m pytest`(전체) → `PY310 -m pytest`(레거시 기준 재확인) → 이관한 DB에서 개수 조회(읽기 전용) → API 스냅샷 비교(T-API-001/002/006-REG-001, T-API-010-REG-001) |
| **⑤ 작업 방법** | 1) 레거시·신규 서버를 각각 복사본 DB로 띄워 Playwright MCP로 주요 화면(홈·빵·매장·블로그·갤러리·검색·문의·About) 스크린샷 비교. 2) `/api/v2/pages/?limit=20` JSON 키 구조 diff. 3) `pip-audit`·`manage.py check --deploy`(설정 보안은 리뷰 항목 — 3단계 결정). 4) 결과를 §4 기록 양식에 기입 |
| **⑥ 선별·실패 규칙** | 이 Phase는 항상 전체 테스트. 차이 발견 시 해당 Phase로 되돌아가 수정하고 그 Phase 게이트부터 다시 통과 |
| **⑦ 완료·게이트** | C-1~C-5 전부 충족, 전후 비교표 차이 0(또는 사람이 승인한 차이만). 게이트: `code-review`(단계 `4 final`, REF `baseline-tests`) PASS → 사람 요청 시 최종 커밋·`modernized` 태그·푸시 |

---

## 4. 실행 · 검증 · 코드 리뷰 누적 기록 양식

9단계에서 Phase(및 hop)마다 아래 블록을 **복사해 이 절 끝에 추가**합니다. 내용은 명령 출력에서만 옮기고, 실행하지 않은 것은 「미실행」, 직접 확인하지 못한 것은 「추측」이라고 씁니다.

````markdown
### [Phase <번호>] <이름> — <YYYY-MM-DD>

| 항목 | 값 |
|---|---|
| 기준 REF → 결과 커밋 | `<REF>` → `<SHA 또는 미커밋>` |
| 인터프리터 · 핵심 버전 | `<PY>` · Python x.y · Django x.y · Wagtail x.y |
| 선행 조건 확인 | 기준점 태그 ✅/❌ · DB 백업 ✅/❌ (`<경로>`) · 직전 게이트 PASS ✅/❌ |

**git diff 요약** (`git diff <REF> --stat` 마지막 줄 그대로)
```
<n files changed, x insertions(+), y deletions(-)>
```

| 바뀐 파일 | 변경 사유 (한 줄) | 매핑 영역 (common / F-*) |
|---|---|---|
| `<path>` | <왜> | <common 또는 F-ID> |

**테스트 실행 결과**

| 종류 | 명령 | 결과 (요약 줄 그대로) | 상태 |
|---|---|---|---|
| 매핑 검증 | `PY tools\check_traceability.py` | `[매핑 검증] …` | 통과/실패/미실행 |
| 영향 선별 | `<--affected가 출력한 명령>` | `<n passed, m failed …>` | 통과/실패/미실행 |
| 전체 회귀 | `PY -m pytest` | `<…>` | 통과/실패/미실행 |
| 브라우저 | `PY -m pytest tests/nav/test_nav_browser.py` | `<…>` | 통과/실패/미실행 |
| 시스템 체크 | `PY -W default::DeprecationWarning manage.py check` | `<…>` | 통과/실패/미실행 |

**실패와 처리**

| 테스트 ID | 원인 (파일:줄) | 조치 | 재검증 결과 |
|---|---|---|---|
| `T-…` | | | |

**code-review 게이트**

| 회차 | 판정 | CRITICAL / MAJOR / MINOR | 리뷰 보고서 |
|---|---|---|---|
| 1 | PASS / NEEDS_FIX | 0 / 0 / 0 | `docs/reports/<YYYYMMDD>-review-<단계>.md` |

**잔여 위험 · 사람 확인 포인트**
- <위험 또는 승인 필요 사항> — 근거: <파일:줄 / 출력>
````

### 기록

(9단계에서 Phase별 블록이 여기에 누적됩니다)

---

## 5. 결정 사항 (2026-12-15 사용자가 권장안 일괄 승인)

| No | 결정 | 권장 | 영향 Phase |
|---|---|---|---|
| D-R1 | "원본 데이터 스키마 변경 금지"를 **프레임워크 필수 마이그레이션 허용 + 행 내용·개수 보존**으로 해석 | 승인 | 2, 4 |
| D-R2 | 레거시 픽스처(`bakerydemo.json`)가 새 버전에서 적재 실패 시 테스트 DB를 만드는 방법 | 픽스처는 그대로 두고, "레거시 DB 스냅샷에 migrate"로 테스트 DB를 만드는 대체 경로를 추가(기대값 불변) — 실패가 확인된 때 다시 승인 | 0, 2 |
| D-R3 | 관리자 전용 `modeladmin`·`wagtailfontawesome` 처리 | fontawesome 제거, modeladmin은 Wagtail 코어의 snippet ViewSet으로 최소 치환(관리자 화면 검증은 범위 밖) | 2 |
| D-R4 | `production.txt`(Elasticsearch 5·boto3 1.9 등 운영 배포용)도 이번 범위에 넣을지 | 범위에 넣되 **사용 중인 것만 유지**하고, 쓰지 않는 운영 패키지(elasticsearch 5 등)는 제거 후보로 보고 | 1 |
| D-R5 | 프런트엔드: JS만 대체(BS3 CSS 유지) vs Bootstrap 5 전면 이관 | JS만 대체 — 화면 차이 최소 | 3 |
| D-R6 | Phase 2를 LTS hop 4개로 나눌지, 최종 버전으로 한 번에 갈지 | LTS hop — 공식 업그레이드 문서의 단계 원칙, 각 hop에서 전체 회귀로 원인 구간을 좁힘 | 2 |

- 승인 결과: D-R1~D-R6 모두 위 「권장」 열대로 확정.
- **D-R3 전제 정정(2026-12-15, Phase 0 중 발견)**: `wagtailfontawesome`은 관리자 전용이 아니다. 공개 페이지의 `templates/includes/head.html`이 `{% load wagtailfontawesome %}{% fontawesome_css %}`로 Font Awesome CSS를 불러오고, 푸터(`includes/footer.html`의 `fa-github` 등)와 브레드크럼(`tags/breadcrumbs.html`의 `fa-home`) 아이콘이 이를 쓴다. 따라서 "제거"는 화면 아이콘을 깨뜨린다 → Phase 2에서 **같은 아이콘 CSS를 정적 파일로 대체한 뒤 제거**하는 방식으로 다시 승인이 필요하다.
