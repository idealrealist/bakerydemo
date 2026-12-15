# 워크플로우 단계별 공식 DOCS · MCP 탐색 리포트
- 작성일: 2026-12-15
- 관련 ID: (해당 없음 — 기능 ID 부여 전)
- 상태: 초안 (승인 전: MCP 설치 없음, CLAUDE.md에 URL 확정 매핑하지 않음)

대상 이관: Python 3.10→3.12 · Django 4.0→6.0 · Wagtail 2.16→8.1 · jQuery 1.12.4/Bootstrap 3.3.7 제거.
근거 표기: [코드] 저장소에서 직접 확인한 사실 · [문서] 공식 문서의 역할 · [추측] 직접 확인하지 못한 판단.
URL 상태는 맨 아래 「URL 확인 결과」에 HTTP 응답으로 기록했다.

## 공통 MCP 후보 (여러 단계에서 재사용)

| MCP | 현재 상태 | 근거 |
|---|---|---|
| Playwright MCP (`mcp__playwright__*`) | **이미 연결됨** — 설치 불필요 | 렌더링·폼 제출·JS 동작을 실제 브라우저로 관측. jQuery/Bootstrap 제거 전후 화면 비교에 필수. |
| Context7 MCP (github.com/upstash/context7) | 미설치 | Django·Wagtail·pytest 문서를 **버전별로** 조회. 모델 지식이 최신 8.1/6.0 변경을 놓칠 위험을 줄임. [추측] 8.1 색인 여부는 설치 후 확인 필요. |
| GitHub MCP (github.com/github/github-mcp-server) | 미설치 (`gh` CLI로 대체 가능) | `wagtail/wagtail` 이슈·릴리스·업그레이드 PR 검색. `gh` CLI로 대부분 가능하므로 우선순위 낮음. |

---

## 1) 체크리스트 설계

| 구분 | 항목 | 설명 |
|---|---|---|
| DOCS | Wagtail 페이지 모델 https://docs.wagtail.org/en/stable/topics/pages.html | [코드] 유저 기능은 `base`·`blog`·`breads`·`locations`의 Page 모델이 만든다. 페이지 유형별 URL·템플릿 규칙을 근거로 기능 항목(F-ID)을 도출. |
| DOCS | Wagtail Form builder https://docs.wagtail.org/en/stable/reference/contrib/forms/ | [코드] `base/models.py`의 FormPage + formfield 5건. 문의 폼(CONTACT)의 제출·랜딩 동작 체크 항목 근거. |
| DOCS | Wagtail API v2 https://docs.wagtail.org/en/stable/advanced_topics/api/v2/usage.html | [코드] `bakerydemo/api.py`가 pages·images·documents 등록. API 도메인의 응답 필드·필터 항목 근거. |
| MCP | Playwright MCP | 실제 사이트를 돌며 메뉴·링크·검색·폼을 수집해 체크리스트 누락을 줄임. 이미 연결됨. |

## 2) 테스트 구축 기준 설계

| 구분 | 항목 | 설명 |
|---|---|---|
| DOCS | pytest-django https://pytest-django.readthedocs.io/en/latest/ | `django_db`·`client`·settings fixture 사용법. CLAUDE.md §4.2 표준(pytest + pytest-django)의 근거. |
| DOCS | pytest parametrize https://docs.pytest.org/en/stable/how-to/parametrize.html | `ids=`로 테스트 ID 부여, 케이스 확장 표준. 커스텀 마커(`feature`, `reg` 등) 등록은 https://docs.pytest.org/en/stable/how-to/mark.html |
| DOCS | Wagtail 테스트 https://docs.wagtail.org/en/stable/advanced_topics/testing.html | `WagtailPageTestCase`·페이지 트리 fixture 방식. 공통 Factory 설계 시 참고. [추측] 외부 관측 원칙상 내부 헬퍼는 최소 사용. |
| MCP | Context7 | pytest·pytest-django 최신 API를 버전 기준으로 확인. 선택 사항. |

## 3) 실제 테스트 구축

| 구분 | 항목 | 설명 |
|---|---|---|
| DOCS | Django 테스트 클라이언트 https://docs.djangoproject.com/en/4.0/topics/testing/tools/ | HTTP 상태·리다이렉트·컨텍스트·`assertContains` 검증. **4.0 문서 기준으로 작성**해 레거시에서 먼저 통과시켜야 함. |
| DOCS | Django fixtures/loaddata https://docs.djangoproject.com/en/4.0/topics/testing/tools/#fixture-loading | [코드] `base/fixtures/bakerydemo.json` + `load_initial_data` 명령이 있음. 기준 데이터(page 31, image 37)를 테스트 DB에 재현하는 근거. |
| DOCS | Wagtail 2.16 API 응답 형식 https://docs.wagtail.org/en/v2.16/advanced_topics/api/v2/usage.html | `/api/v2/pages/` JSON 구조 스냅샷의 기준 버전 문서. 완료 조건 3번 검증 대상. |
| MCP | Playwright MCP | JS 의존 동작(내비 토글, 갤러리 등) 기준 스크린샷·DOM 상태 기록. 프런트엔드 교체 후 비교 기준이 됨. |

## 4) 체크리스트 기반 기능-코드-테스트 매핑

| 구분 | 항목 | 설명 |
|---|---|---|
| DOCS | pytest 플러그인·훅 https://docs.pytest.org/en/stable/how-to/writing_hook_functions.html | `pytest_collection_modifyitems`로 `feature` 마커를 수집해 mapping.yaml과 대조 가능. §4.3 자동 검증의 구현 근거. |
| DOCS | PyYAML https://pyyaml.org/wiki/PyYAMLDocumentation | features.yaml·mapping.yaml 파싱. `safe_load`만 사용. [코드] 현재 `.venv`에 PyYAML 없음 → 설치 필요. |
| DOCS | Django URL 해석 https://docs.djangoproject.com/en/4.0/topics/http/urls/ | [코드] `bakerydemo/urls.py`의 라우팅이 기능→코드 경로 매핑의 출발점. |
| MCP | (추천 없음) | 매핑은 저장소 내부 파일 작업이라 기본 도구(Read/Grep)로 충분. MCP 추가 효용 낮음. |

## 5) 안전한 이관을 위한 단계별 수정 워크플로우

| 구분 | 항목 | 설명 |
|---|---|---|
| DOCS | Wagtail 업그레이드 가이드 https://docs.wagtail.org/en/stable/releases/upgrading.html | 한 번에 건너뛰지 말고 LTS를 거쳐 단계 업그레이드 권장. 2.16→(3.0 import 경로 변경)→…→8.1 순서 근거. [코드] `urls.py`의 `wagtail.core` import가 3.0에서 깨짐. |
| DOCS | Wagtail 릴리스 노트 https://docs.wagtail.org/en/stable/releases/index.html | 버전별 "Upgrade considerations" 절이 깨지는 변경 목록. 각 단계 착수 전 읽음. 호환 Django/Python 범위는 https://docs.wagtail.org/en/stable/releases/upgrading.html#compatible-django-python-versions |
| DOCS | Django 업그레이드 · deprecation https://docs.djangoproject.com/en/stable/howto/upgrade-version/ , https://docs.djangoproject.com/en/dev/internals/deprecation/ | `-W error::DeprecationWarning`로 경고를 먼저 없애고 다음 버전으로. 4.0→4.2→5.2→6.0 경로 근거. |
| DOCS | Python 3.12 변경 https://docs.python.org/3/whatsnew/3.12.html | `distutils` 제거 등. [코드] `check` 실행 시 wagtailfontawesome의 `pkg_resources` 경고 확인됨 → 해당 패키지 교체/제거 검토 대상. |
| DOCS | Bootstrap 5 이관 https://getbootstrap.com/docs/5.3/migration/ · jQuery Migrate https://github.com/jquery/jquery-migrate | [코드] `static/js/`의 jQuery 1.12.4·Bootstrap 3.3.7. 템플릿 클래스 변경 범위 산정 근거. jQuery 완전 제거 시 대체 JS 범위는 사람이 결정할 사항. |
| 스킬 | `upgrade-wagtail` (`..\optional-skills\`) | Wagtail 코어 팀 작성 고정본. 단계 순서·의존성 확인용. 단, "단계마다 커밋·테스트 수정" 지시는 CLAUDE.md §5.3대로 무시. 설치는 승인 후. |
| MCP | Context7 | 단계마다 해당 버전 문서를 정확히 조회(예: Wagtail 5.2 vs 6.0 API 차이). 이 단계에서 효용 가장 큼. |

## 6) 코드 리뷰 설계

| 구분 | 항목 | 설명 |
|---|---|---|
| DOCS | Django 보안 체크 https://docs.djangoproject.com/en/stable/howto/deployment/checklist/ | `manage.py check --deploy` 항목을 리뷰 체크리스트에 포함. 보안 취약점 해소 확인 근거. |
| DOCS | pip-audit https://github.com/pypa/pip-audit | 최종 의존성의 알려진 취약점 0건을 객관적으로 확인. 문제 1(취약점 100건 이상) 해소 증명. |
| DOCS | Claude Code 서브에이전트 https://code.claude.com/docs/en/sub-agents | CLAUDE.md §5.2 "독립 검증은 맥락 비상속" 리뷰어 구성 근거. |
| 스킬 | `code-review` / `requesting-code-review` (`..\optional-skills\`), 내장 `/code-review`·`/security-review` | 둘 다 새 맥락의 서브에이전트로 리뷰 → 작성자 편향 방지. 기준점 태그 이후 diff를 Standards·Spec 두 축으로 검토. |
| MCP | GitHub MCP (선택) | PR 단위 리뷰 코멘트를 남길 때만 필요. 로컬 리뷰만 하면 불필요. |

---

## 추천 요약 (승인 요청)

| 우선순위 | 대상 | 이유 |
|---|---|---|
| 1 | Playwright MCP — 이미 연결, 추가 작업 없음 | 화면 동작 유지(완료 조건 2) 검증 수단 |
| 2 | Context7 MCP 설치 | 6단계 이관 각각의 버전별 문서 조회 정확도 |
| 3 | 스킬 `upgrade-wagtail`, `code-review` 설치 | 5)·6) 단계 절차 보강 |
| 보류 | GitHub MCP | `gh` CLI로 대체 가능 |

## URL 확인 결과

- 2026-12-15 `curl -L`로 본문에 적은 DOCS URL 24개를 확인했고, 24개 모두 HTTP 200이었다. 페이지가 열린다는 것만 확인했고, 본문 내용이 설명과 맞는지는 다 읽어 보지 않았다(「추측」 수준의 요약이 섞여 있을 수 있다).
- MCP 저장소 주소(github.com/upstash/context7, github.com/github/github-mcp-server)는 이번 확인에 포함하지 않았다.
- 버전 문서의 Django 4.0 URL은 현재 레거시 기준이다. 이관 단계마다 해당 버전 URL로 바꿔 읽는다.
