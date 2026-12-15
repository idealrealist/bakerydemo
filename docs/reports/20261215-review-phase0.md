# Phase 0 코드 리뷰 게이트 기록
- 작성일: 2026-12-15
- 관련 ID: F-HOME-001 ~ F-SITE-002 (59개), T-* 125개
- 상태: 검토중

## 1차 리뷰 — NEEDS_FIX
- 단계: Phase 0 (기준점 테스트 하네스, 레거시 `.venv`) · 기준 REF `harness-ready`(047e233)
- 명령 결과(리뷰어 실행): `[매핑 검증] 기능 59개 · 테스트 125개 · 오류 0 · 경고 1` / `123 passed, 2 xfailed, 371 warnings in 30.80s` / `manage.py check`: `System check identified no issues (0 silenced).`
- 앱 코드(`bakerydemo/`, `requirements/`, `manage.py`, 픽스처) diff 없음. 기존 기대값 변경 없음(C7).

| # | 심각도 | 지적 | 조치 |
|---|---|---|---|
| 1 | MAJOR | `tests/__init__.py`, `tests/*/__init__.py` 11개가 매핑에 없음(C3 「매핑 없는 파일」) | `feature-map.json` `common.paths`에 추가 → `--write-md`·CT 오류 0, C3에서 「매핑 없는 파일」 사라짐 |
| 2 | MINOR | `docs/ROADMAP.md` 변경(D-R 승인·D-R3 정정)은 Phase 0 범위 밖 문서 | 사람 확인 사항 — 승인 사실(2026-12-15 「권장안 일괄 승인」) |
| 3 | MINOR | `BAKERY_WRITE_SNAPSHOTS=1`이면 스냅샷 자기 재작성 | 조치 없음 — freeze 후 `tests/fixtures/**` 잠금으로 차단 |
| 4 | MINOR | ROADMAP 「테스트 ID 60개」 수치 | Phase 0 ④ 행을 125개로 갱신(§1 원인 표의 60개는 당시 상태 서술이라 유지) |
| 5 | MINOR | 레거시 원래의 deprecation 경고 | Phase 2에서 처리 |
| 6 | MINOR | 브라우저 테스트 고정 대기·BS3 선택자 | 참고(D-R5로 마크업 유지) |

사람 결정 필요(리뷰어 제기): ① `--freeze`가 `tests/support/compat.py`까지 잠가 Phase 2의 허용된 compat 수정과 충돌 ② 이 프로젝트 `.venv`로 띄운 runserver :8040(사용자 프로세스)이 실DB를 열고 있음 ③ REF 이전 실DB Query 4~6행 삭제의 승인 기록(대화에서 사용자 지시로 수행) ④ ROADMAP 승인 문구 확인.

수정 후 회귀: `[매핑 검증] 기능 59개 · 테스트 125개 · 오류 0 · 경고 1` / `123 passed, 2 xfailed in 32.30s`

## 2차 리뷰 — PASS
- 명령 결과(리뷰어 실행): `[매핑 검증] 기능 59개 · 테스트 125개 · 오류 0 · 경고 1` / C3 `변경 파일 39개 → 전체 회귀: 예` / `123 passed, 2 xfailed, 371 warnings in 31.37s` / `System check identified no issues (0 silenced).`
- 1차 MAJOR 수정 적절(`feature-map.json:49-50`, fnmatch `*`가 하위 경로도 포함). 신규 CRITICAL·MAJOR 0.
- MINOR: ① 레거시 원래의 deprecation 경고(Phase 2) ② ROADMAP 범위 밖 변경 — 사람 확인 ③ `tests/nav/test_nav.py:48`, `test_nav_browser.py:44`가 앱 모델을 직접 import(V-10 위반 아님, factory로 옮기기 선택).
- 미결 사람 결정: 1차의 ①~④ 그대로. 리뷰어 메모 — 게이트는 L4(Opus · effort high 이상)인데 이번 리뷰는 더 낮은 effort로 실행됨.
