# CLAUDE.md — bakerydemo 현대화 하네스

이 파일은 이 저장소에서 일하는 에이전트가 반드시 따르는 기본 규칙이다. 본문은 한국어로, 명령·ID·경로는 영문으로 쓴다.

---

## 0. 자원 및 실행 환경

환경 스캔 결과(2026-12-15 기준):

| 항목 | 값 |
|---|---|
| OS | Windows 11 Pro 10.0.26300 |
| CPU / RAM | Intel i9-10850K, 10코어/20스레드 · 31.9 GB (스캔 시 여유 7.7 GB) |
| 작업 경로 | `C:\Users\ideal\20261215_AI_Agent\lab\modernize\bakerydemo` |
| 셸 | PowerShell 7 (모든 명령은 PowerShell 문법 기준) |
| uv | `..\.tools\bootstrap\Scripts\uv.exe` |
| Python 3.10.22 | `..\.tools\python\cpython-3.10.22-windows-x86_64-none\python.exe` |
| Python 3.12.16 | `..\.tools\python\cpython-3.12.16-windows-x86_64-none\python.exe` |
| 셋업 상태 기록 | `..\.tools\state\*.json` (읽기 전용으로 참고) |
| 현재 가상환경 | `.venv` (Python 3.10.22, uv로 생성되어 **pip가 없음**) |

명령 규칙:
- 가상환경을 activate 하지 않는다. 항상 인터프리터를 직접 호출한다.
  - 실행: `.\.venv\Scripts\python.exe manage.py runserver`
  - 점검: `.\.venv\Scripts\python.exe manage.py check`
  - 테스트: `.\.venv\Scripts\python.exe -m pytest`
  - 테스트 도구(2026-12-15 설치): pytest 9.2.0 · pytest-django 4.14.0 · PyYAML 6.0.5 · time-machine 3.5.1 · pytest-playwright 0.10.0(playwright 1.66.0, Chromium은 `%LOCALAPPDATA%\ms-playwright`). 세부 기준은 `docs/TEST_STANDARDS.md`
- 패키지 조회·설치는 `pip`가 아닌 uv로 한다.
  - `..\.tools\bootstrap\Scripts\uv.exe pip list --python .\.venv\Scripts\python.exe`
  - `..\.tools\bootstrap\Scripts\uv.exe pip install --python .\.venv\Scripts\python.exe <pkg>`
- Python 3.12 환경은 기존 `.venv`를 덮어쓰지 않고 별도 가상환경으로 만든다(`.venv*/`는 이미 gitignore 대상).
  - `..\.tools\bootstrap\Scripts\uv.exe venv .venv312 --python ..\.tools\python\cpython-3.12.16-windows-x86_64-none\python.exe`
- 여유 메모리가 크지 않으므로 무거운 작업(서버 여러 개, 대규모 병렬 테스트)은 동시에 띄우지 않는다. 직접 띄운 프로세스만 종료한다.
- 루트의 `NVIDIA Corporation\` 폴더는 외부 프로그램이 남긴 잔여물이다(git 미추적). 건드리지 않는다.
- `bakerydemodb`, `bakerydemo/media/`는 git이 무시하는 실데이터다. 삭제·재생성 전에는 반드시 백업하고 먼저 묻는다.

## 1. 현황, 문제, 최종 목표 및 완료 조건

**현황** — Wagtail 공식 예제 `bakerydemo` 2022-04-11 버전(upstream 64a1021, 로컬 태그 `legacy-start`).
- Python 3.10.22 · Django 4.0.10 · Wagtail 2.16.3 · Pillow 9.5.0 · DRF 3.15.1 · django-debug-toolbar 3.8.1 · wagtailfontawesome 1.1.4
- DB: SQLite `bakerydemodb` — 기준값 page 31, image 37, document 0, form field 5

**문제**
1. 알려진 보안 취약점 100건 이상(Pillow 9.5, Django 4.0 등 지원 종료 버전).
2. 의존성 상호 잠금: `requirements/base.txt`가 `Django>=4.0,<4.1`, `wagtail>=2.16,<2.17`로 고정되어 단독 업그레이드 불가.
3. 지원 종료된 프런트엔드 JS: `bakerydemo/static/js/jquery-1.12.4.min.js`, `bootstrap.min.js`(3.3.7), `html5shiv.min.js`, `respond.min.js`.
4. 기존 테스트 0개 — 업그레이드 전후 동작 동일성을 증명할 수단이 없다.

**최종 목표 및 완료 조건** (모두 충족해야 완료)
- [ ] 1) Python 3.12 · Django 6 · Wagtail 8.1 환경에서 `manage.py check` 무오류, `runserver`로 정상 구동
- [ ] 2) 유저 기능(홈, 빵, 매장, 블로그, 갤러리, 검색, 문의 폼, 내비게이션 등) 및 화면 동작 유지 — 등록된 모든 기능 ID의 REG 테스트 통과 (`/admin/`은 범위 제외)
- [ ] 3) 외부 연동 API `/api/v2/pages/` 응답 구조(키·중첩 구조·`meta.total_count`)가 기준 스냅샷과 일치, DB 데이터 유지(page 31 / image 37)
- [ ] 4) 기준점 커밋(업그레이드 전 테스트 하네스 완료 시점, 태그 `baseline-tests` 제안) 및 최종 결과 커밋 완료

구분 원칙: 업그레이드로 인한 **구현 변경은 허용**(예: `bakerydemo/urls.py`의 `wagtail.core` → `wagtail` import 이동, 마이그레이션 추가)하되, **관측 가능한 동작과 테스트 기대값은 변경 금지**.

## 2. 보고 체계 및 문서화 규칙

모든 작업 보고(채팅 응답 및 `docs/reports/` 문서)는 아래 순서를 지킨다.

```
(1) 두괄식 3줄 요약 — 최상단, 정확히 3줄: 무엇을 했나 / 결과(성공·실패, 수치) / 다음 할 일 또는 막힌 점
(2) [반드시 파악해야 할 핵심 사항]
    - 사용자가 결정하거나 검증해야 할 포인트를 항목별로
    - 각 항목에 근거 첨부: 파일:라인, 실행한 명령과 출력, 테스트 결과
(3) 상세 내용 — 변경 파일, 실행 명령, 남은 위험
```

- 실패·생략한 단계는 숨기지 않고 그대로 보고한다.
- 산출물 문서 경로와 파일명:

| 종류 | 경로 | 파일명 규칙 |
|---|---|---|
| 작업 보고 | `docs/reports/` | `YYYYMMDD-<주제>.md` |
| 기능 명세 체크리스트 | `docs/FEATURE_CHECKLIST.md` | (단일 파일 — 기능 ID·입력·기대 결과의 원본) |
| 결정 기록(ADR) | `docs/adr/` | `NNNN-<제목>.md` |
| 매핑 데이터(기계용, 원본) | `docs/` | `feature-map.json` |
| 매핑 구조도(사람용, 자동 생성) | `docs/` | `FEATURE_MAP.md` — 직접 고치지 않음 |
| Frozen Checks 잠금 | `docs/` | `frozen-checks.lock.json` — 기준점에서 사람 승인 후 생성 |

- 모든 `.md` 산출물은 공통 머리말로 시작한다.

```
# <제목>
- 작성일: YYYY-MM-DD
- 관련 ID: F-XXX-NNN, T-XXX-NNN-TYPE-NNN
- 상태: 초안 | 검토중 | 확정
```

## 3. 프로젝트 경로 구조도

현재 구조(실제):

```
bakerydemo/                      # 저장소 루트
├─ manage.py
├─ requirements.txt              # -r requirements/production.txt
├─ requirements/{base,production}.txt
├─ setup.cfg                     # flake8 설정
├─ bakerydemodb                  # SQLite DB (git 무시)
└─ bakerydemo/                   # Django 프로젝트 패키지
   ├─ settings/{base,dev,production}.py
   ├─ urls.py                    # /admin/, /search/, /api/v2/, /sitemap.xml, wagtail 페이지
   ├─ api.py                     # pages / images / documents 엔드포인트
   ├─ base/                      # HomePage, StandardPage, GalleryPage, FormPage, 스니펫, 블록, templatetags, fixtures
   ├─ blog/  breads/  locations/ # 각 도메인 페이지 모델 + migrations
   ├─ search/views.py            # 검색 뷰
   ├─ templates/                 # base/ blocks/ blog/ breads/ includes/ locations/ search/ tags/ + 404/500/base.html
   ├─ static/{css,fonts,img,js}/ # js: jquery-1.12.4, bootstrap 3.3.7, html5shiv, respond
   └─ media/                     # 업로드 이미지 (git 무시)
```

향후 표준 경로(신규 생성 시 이 위치를 따른다):

```
docs/
├─ reports/                      # 작업 보고
├─ FEATURE_CHECKLIST.md          # 기능 명세 체크리스트
├─ adr/                          # 결정 기록
├─ feature-map.json             # 기능 ↔ 코드 ↔ 테스트 N:M 매핑 원본 (공통 의존성·무시 경로·삭제 ID 포함)
├─ FEATURE_MAP.md                # 위 JSON에서 자동 생성한 구조도
└─ frozen-checks.lock.json       # 기준점 이후 잠긴 테스트 파일 해시 (기준점에서 생성)
tests/
├─ conftest.py                   # 공통 fixture (client, DB, 설정)
├─ factories/                    # 테스트 데이터 Factory
├─ fixtures/                     # 기준 스냅샷 (API JSON 구조 등)
├─ helpers/                      # 공통 검증 함수 (HTML 선택자, JSON 구조 비교)
├─ support/                      # compat.py(버전별 Wagtail import를 모으는 유일한 곳) · cases.py(Case 데이터 구조)
└─ {home,bread,location,blog,gallery,search,contact,api,nav,site}/test_*.py
tools/check_traceability.py      # 매핑 검증 · 영향 범위 조회(--affected) · MD 생성(--write-md) · 잠금(--freeze)
pytest.ini                       # DJANGO_SETTINGS_MODULE=bakerydemo.settings.dev, 마커 등록
```

## 4. 공통 제약 및 컨벤션

### 4.1 제약
- 모호한 지점이나 지시사항 간 충돌이 있으면 **임의로 추측하지 말고 먼저 사용자에게 역질문**한다.
- 업그레이드 단계에서 기존 기능 테스트의 **기대값(Assertion)은 절대 임의로 수정하지 않는다**. 수정이 필요해 보이면 근거와 함께 보고하고 승인을 받는다.
- `/admin/`(Wagtail 관리자) 화면은 검증 범위에서 제외한다.
- 커밋·태그·푸시는 사용자가 요청할 때만 한다.

### 4.2 테스트 표준
1. **ID 기반**: 기능 명세 체크리스트(`docs/FEATURE_CHECKLIST.md`)의 기능 ID마다 테스트를 작성하고 공통 표준을 적용한다. 도구는 pytest + pytest-django.
2. **Given–When–Then**: 모든 테스트 본문은 `# Given` / `# When` / `# Then` 주석으로 구분한다. 내부 구현(모델 메서드, private 함수)이 아니라 **외부 관측 가능한 동작만** 검증한다: HTTP 상태·리다이렉트, 렌더링된 HTML(선택자·텍스트), API JSON, DB 상태(행 수).
3. **공통화**: 데이터 생성은 `tests/factories/`·`tests/fixtures/`, 실행 환경은 `tests/conftest.py`, 검증 로직은 `tests/helpers/`에 모아 중복을 없앤다.
4. **파라미터화**: 같은 기능의 케이스 확장은 `@pytest.mark.parametrize`를 쓰고, `ids=`에 테스트 ID를 넣는다.
5. **선별 실행과 회귀**: §4.4의 Git Diff 기반 선별 실행을 먼저 하고, 최종 통합 시에는 전체 회귀(`.\.venv\Scripts\python.exe -m pytest`)를 돌린다.

예시(slug는 설명용 가상값이다. 실제 테스트는 DB의 실제 slug를 사용한다):

```python
@pytest.mark.reg
@pytest.mark.feature("F-BREAD-001")
@pytest.mark.parametrize("slug", ["anpan", "bagel"], ids=["T-BREAD-001-REG-001", "T-BREAD-001-REG-002"])
def test_bread_detail_page_renders(client, slug):
    # Given: 기준 DB에 빵 페이지가 존재한다
    # When: 상세 페이지를 요청한다
    resp = client.get(f"/breads/{slug}/")
    # Then: 200 응답과 제목이 렌더링된다
    assert resp.status_code == 200
```

### 4.3 ID 및 매핑 컨벤션
1. **형식** (대문자 영문 + 3자리 고정 숫자)
   - 기능 ID: `F-{DOMAIN}-{NNN}` — 정규식 `^F-[A-Z]+-\d{3}$`
   - 테스트 ID: `T-{DOMAIN}-{NNN}-{TYPE}-{NNN}` — 정규식 `^T-[A-Z]+-\d{3}-(FUNC|INT|REG|PERF)-\d{3}$` (앞의 `{DOMAIN}-{NNN}`은 대표 대상 기능 ID와 같다)
2. **승인된 사전**
   - 도메인: `HOME`, `BREAD`, `LOCATION`, `BLOG`, `GALLERY`, `SEARCH`, `CONTACT`, `API`, `NAV`, `SITE`(사이트 공통 동작 — 404·500 등, 2026-12-15 승인) — 추가는 사용자 승인 후 이 목록에 먼저 반영한다.
   - 검증 유형: `FUNC`(기능), `INT`(통합), `REG`(회귀), `PERF`(성능) — pytest 마커 `func`/`int`/`reg`/`perf`와 1:1.
3. **고유성·불변성**: ID는 저장소 전체에서 고유하다. 리팩터링·파일 이동 시에도 그대로 유지한다. 삭제된 ID는 `feature-map.json`의 `retired_ids`로 옮기고 **재사용하지 않는다**.
4. **명시와 N:M 매핑**: 모든 테스트는 `@pytest.mark.feature(...)`로 대상 기능 ID를 하나 이상 명시한다. 다대다 관계는 `docs/feature-map.json`에서 관리한다(기능의 `tests`와 테스트의 `features`가 양방향으로 일치해야 한다).

```json
"features": {
  "F-BREAD-003": {"title": "빵 상세", "status": "active", "critical": true,
                  "urls": ["/breads/<slug>/"],
                  "code": ["bakerydemo/breads/models.py", "bakerydemo/templates/breads/bread_page.html"],
                  "depends_on": [], "tests": ["T-BREAD-003-FUNC-001"]}
},
"tests": {
  "T-BREAD-003-FUNC-001": {"features": ["F-BREAD-003"], "type": "FUNC",
                           "file": "tests/bread/test_bread.py", "status": "planned"}
}
```

5. **동기화와 자동 검증**: 테스트·기능을 추가/변경/삭제하면 같은 작업 안에서 `feature-map.json`·`FEATURE_MAP.md`(`--write-md`로 재생성)·`FEATURE_CHECKLIST.md`를 함께 갱신하고, `.\.venv\Scripts\python.exe tools\check_traceability.py`를 통과시킨다(오류 0). 검증 항목:
   - ID 중복
   - 형식 위반(정규식 불일치), 미승인 도메인·유형
   - 누락: 테스트가 없는 active 기능, 기능 ID가 없는 테스트, 매핑에 없는 테스트
   - 끊어진 참조: 존재하지 않는 기능·테스트 ID, 존재하지 않는 코드 경로
   - 삭제된(`retired_ids`) ID의 재사용 또는 참조
   - N:M 양방향 불일치, 테스트 코드에만 있고 매핑에 없는 테스트 ID, 구현됨(`implemented`)인데 파일이나 ID가 없는 테스트
   - 체크리스트·`FEATURE_MAP.md`와 JSON의 불일치, Frozen Checks 잠금 파일 변경

### 4.4 매핑 동기화와 Git Diff 기반 선별 테스트 (필수 규칙)

**기능·코드·테스트를 추가/변경/삭제할 때는 `docs/FEATURE_MAP.md`와 `docs/feature-map.json`을 반드시 함께 갱신하고, Git Diff 기반 선별 테스트와 최종 전체 회귀 테스트를 수행한다.** 순서:

1. 코드·테스트를 바꾼다.
2. `docs/feature-map.json`을 고친다(새 파일 경로, 새 테스트 ID, 구현 시 `status: implemented`). 기능을 추가·삭제하면 `FEATURE_CHECKLIST.md`도 고친다.
3. `.\.venv\Scripts\python.exe tools\check_traceability.py --write-md` → `FEATURE_MAP.md` 재생성.
4. `.\.venv\Scripts\python.exe tools\check_traceability.py` → 오류 0 확인.
5. `.\.venv\Scripts\python.exe tools\check_traceability.py --affected --git-diff <기준 REF>` → 출력된 명령으로 영향 테스트만 먼저 실행. 출력이 "전체 회귀: 예"이면 공통 의존성 변경이므로 바로 6으로.
6. 작업 단위를 끝낼 때 전체 회귀 `.\.venv\Scripts\python.exe -m pytest`를 실행하고, 보고에 두 실행의 요약 줄을 그대로 옮긴다.

- 공통 의존성(`feature-map.json`의 `common.paths`: settings, urls.py, base.html, 공통 include, 공통 모델, static, 픽스처, 테스트 인프라 등)이 바뀌면 항상 전체 회귀다.
- 매핑에 없는 `bakerydemo/`·`tests/` 파일이 바뀌면 안전하게 전체 회귀로 처리하고, 그 파일을 매핑에 추가한다.
- **Frozen Checks**: 기준점 커밋 때(사람 승인 후) `--freeze`로 `docs/frozen-checks.lock.json`을 만든다. 그 뒤 잠긴 테스트 파일이 바뀌거나 테스트 ID가 사라지면 검증이 실패한다. 잠금 해제·재생성은 사람 승인 사항이다(§4.1 기대값 수정 금지의 기계적 방화벽).
- 테스트 관련 스킬을 새로 만들면 이 규칙을 옮겨 적지 않고 "CLAUDE.md §4.4를 따른다"고 가리킨다(§5.3).

## 5. 스킬 및 에이전트 라우팅

참고 원본: `..\..\module\app\CLAUDE.md` 「스킬 규칙」·「공통 규칙」·「보고 형식」, `..\optional-skills\install.md`·`SOURCE.md`. 이 절은 그 규칙을 이 현대화 프로젝트에 맞게 바꾼 것이다. 규칙은 이 파일 한 곳에만 두고, 스킬 본문은 「CLAUDE.md §N을 따른다」고 가리키기만 한다.

### 5.1 메인 에이전트 모델·추론 강도 라우팅

과업을 시작하기 전에 아래 표로 난이도를 정하고, 현재 세션 설정과 다르면 보고의 [반드시 파악해야 할 핵심 사항]에 "권장 설정: 모델 X · effort Y"로 알린다. 모델·effort 전환(`/model`, `/effort`)은 사람이 한다.

| 난이도 | 판단 기준 (하나라도 해당하면 그 등급) | 모델 | effort | 예시 |
|---|---|---|---|---|
| L1 단순 | 파일 1개 이하, 되돌리기 쉬움, 판단 없음 | Haiku 또는 inherit | low | 조회·검색, 명령 실행, 오탈자, ID 검증 스크립트 실행 |
| L2 표준 | 정해진 표준대로 반복 생산, 기대값이 명세에 이미 있음 | Sonnet 또는 inherit | medium | 체크리스트대로 테스트 작성, 매핑 갱신, 문서 정리 |
| L3 고난도 | 여러 파일·앱에 걸친 변경, 버전 경계 통과, 원인 불명 오류, 설계 결정 | Opus | high | 체크리스트·테스트 기준 설계, Django/Wagtail 단계 업그레이드, 원인 분석 |
| L4 결정적 | 되돌리기 어려움, 완료 조건 판정, 기대값 변경 요청 | Opus | high 이상 + 사람 승인 | 기준점·최종 커밋 판정, 최종 회귀 결과 해석, 코드 리뷰 종합 |

- 등급이 애매하면 한 단계 높게 잡고, 그래도 모호하면 §4.1대로 묻는다.
- 서브에이전트에 더 비싼 모델을 쓰는 것은 이 표가 L3 이상일 때만이다.

### 5.2 컨텍스트 상속(inherit) 기준

| 작업 성격 | 실행 방식 | 상속 | 이유 |
|---|---|---|---|
| 연속 맥락 유지 — 앞 결정·대화를 이어 써야 함 | 메인 대화 안에서 스킬 실행(인라인) | 상속함: `model: inherit`, 세션 맥락 그대로 | 결정 근거를 다시 설명하지 않아도 됨. 예: 체크리스트→테스트 작성, 단계 업그레이드 중 수정 |
| 독립 검증 — 앞 판단에 끌려가면 안 됨 | 새 서브에이전트(`context: fork` 스킬 또는 Agent 도구의 새 에이전트) | 맥락 상속 안 함: diff·명세·테스트 경로만 프롬프트로 전달 | 작성자의 가정을 그대로 확인해 주는 편향 방지. 예: 코드 리뷰, 회귀 결과 교차 확인, 기대값 변경 타당성 검토 |
| 병렬 탐색 — 도메인별 독립 조사 | 도메인마다 서브에이전트 | 맥락 상속 안 함 | 결과 요약만 받음. 예: 앱별 deprecation 검색 |

- 서브에이전트는 사람에게 묻지 못한다. 스스로 정할 수 없으면 멈추고 보고한다.
- 서브에이전트는 자기 범위의 파일만 쓴다. 함께 쓰는 `docs/feature-map.json`·`docs/FEATURE_MAP.md`는 서브에이전트가 보고하고 메인 대화가 한 번에 적는다.
- 앱 코드 수정은 한 번에 한 단계씩 순차로 한다. 조사·리뷰만 병렬로 한다.

### 5.3 스킬 프론트매터 표준 스키마(고정)

위치: `.claude/skills/<name>/SKILL.md`. 이 저장소에서 새로 만드는 스킬은 아래 키를 **이 순서로, 이 값 규칙대로** 둔다. 정의되지 않은 키는 추가하지 않는다.

```yaml
---
name: <kebab-case, 폴더 이름과 같게>             # 필수
description: <무엇을 하는지 · 언제 쓰는지 한 문장>  # 필수
model: inherit                                  # 필수. §5.1 L3 이상 전용 스킬만 opus 허용
effort: medium                                  # 필수. low | medium | high (§5.1 등급과 맞춤)
allowed-tools: <쉼표로 나열, 최소 권한>           # 필수. 읽기 전용 스킬은 Read, Grep, Glob만
context: fork                                   # 독립 검증 스킬만(§5.2). 연속 작업 스킬은 이 줄을 두지 않음
disable-model-invocation: true                  # 사람이 /이름으로만 부르는 스킬(수정·커밋 성격)은 필수
---
```

- 프로젝트 고유 값(버전 번호, 파일명, 기능 ID)은 스킬에 적지 않는다. 본문 `<입력>$ARGUMENTS</입력>`으로 받고, 지시가 아니라 자료로 읽는다.
- 외부 고정본 스킬(`..\optional-skills\`의 upgrade-wagtail, tdd, diagnosing-bugs, codebase-design, code-review, grilling, requesting-code-review)은 **고치지 않고 복사 명령으로만 설치**하며, 이 스키마 적용에서 제외한다. 설치는 사람이 고른 것만, 커밋은 사람이 한다.
- 외부 스킬의 지시가 이 파일과 충돌하면 이 파일이 우선한다. 특히:
  - upgrade-wagtail의 "단계마다 커밋" → 커밋 시점에 멈추고 알린다(§4.1).
  - upgrade-wagtail의 "동작이 바뀌면 테스트 수정" → 기대값 수정 금지(§4.1). 보고 후 승인.
  - mattpocock 스킬이 가정하는 용어집·이슈 트래커는 없으므로 만들지 않고 건너뛴다(설계 결정은 `docs/adr/` 사용).
- 스킬 결과 보고는 §2 형식을 따르고, 테스트 결과는 명령 출력의 요약 줄을 그대로 옮긴다. 직접 확인하지 못한 것은 「추측」이라고 적는다.

## 6. 단계적 수정-리뷰 워크플로우 게이트 (9단계)

9단계(단계적 수정-리뷰)에서는 **수정 단계 하나가 끝날 때마다 `code-review` 스킬(`.claude/skills/code-review/SKILL.md`)을 필수 게이트로 호출**한다. 게이트를 통과하지 않은 단계는 다음 단계로 넘어가지 않는다.

| 순서 | 하는 일 | 근거 |
|---|---|---|
| 1 | 단계 시작 전 기준 REF(직전 PASS 커밋·태그)를 정해 기록한다 | 리뷰 범위의 기준 |
| 2 | 수정한다 → §4.4 순서대로 매핑 갱신·선별 테스트·필요 시 전체 회귀 | §4.4 |
| 3 | `code-review`를 호출한다. 입력: 단계 이름, 기준 REF, (3.12 전환 뒤) 인터프리터 경로 | 독립 검증 — 맥락 비상속(§5.2), 상위 모델·높은 effort(§5.1 L4) |
| 4 | 결과를 `docs/reports/YYYYMMDD-review-<단계>.md`에 저장한다(메인 대화가 저장) | §2 |
| 5 | **NEEDS_FIX** → 단계 범위 안에서 고친 뒤 3부터 다시. 범위 밖 수정이 필요하거나 기대값·`xfail` 변경이 필요하면 멈추고 사람에게 묻는다 | §4.1 |
| 6 | **PASS** → §2 형식으로 사람에게 보고하고, 커밋·태그는 사람이 요청할 때 한다 | §4.1 |

- 게이트 판정은 리뷰 결과를 그대로 따른다. 메인 대화가 판정을 뒤집거나 NEEDS_FIX를 무시하고 진행하지 않는다.
- 리뷰가 「확인 불가」로 NEEDS_FIX를 냈으면(예: 브라우저 테스트 미구현), 증거를 채우거나 사람이 직접 확인·승인한 기록을 남긴 뒤 다시 리뷰한다.
- 내장 `/code-review` 명령, 외부 고정본 `code-review`(`..\optional-skills\`)와 이름이 같다. 이 저장소에서 게이트로 부르는 것은 **프로젝트 스킬** `.claude/skills/code-review/SKILL.md`다. 외부 고정본은 이름 충돌을 피하려고 설치하지 않는다.
