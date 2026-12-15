"""기능-코드-테스트 매핑 검증 · 영향 범위 조회 · 문서 생성 · Frozen Checks.

원본 데이터: docs/feature-map.json  (docs/FEATURE_MAP.md는 이 스크립트가 생성한다)

사용법 (저장소 루트에서, PowerShell):
  .\\.venv\\Scripts\\python.exe tools\\check_traceability.py                   # 무결성 검증 (기본)
  .\\.venv\\Scripts\\python.exe tools\\check_traceability.py --write-md        # FEATURE_MAP.md 다시 생성
  .\\.venv\\Scripts\\python.exe tools\\check_traceability.py --affected FILE…  # 변경 파일 → 영향 기능·테스트
  .\\.venv\\Scripts\\python.exe tools\\check_traceability.py --affected --git-diff [REF]   # git diff --name-only REF 사용
  .\\.venv\\Scripts\\python.exe tools\\check_traceability.py --freeze          # 기준점에서 Frozen Checks 잠금 파일 생성(사람 승인 후)

종료 코드: 0 = 통과, 1 = 오류(ERROR) 있음. WARN은 실패로 보지 않는다.
"""
from __future__ import annotations

import argparse
import fnmatch
import hashlib
import json
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
MAP = ROOT / "docs" / "feature-map.json"
MD = ROOT / "docs" / "FEATURE_MAP.md"
CHECKLIST = ROOT / "docs" / "FEATURE_CHECKLIST.md"
FROZEN = ROOT / "docs" / "frozen-checks.lock.json"
FREEZE_EXCLUDE = {"tests/support/compat.py"}  # 잠그지 않는 파일(사람 승인 사항)

FEATURE_RE = re.compile(r"^F-([A-Z]+)-(\d{3})$")
TEST_RE = re.compile(r"^T-([A-Z]+)-(\d{3})-([A-Z]+)-(\d{3})$")
TEST_ID_IN_CODE = re.compile(r"\bT-[A-Z]+-\d{3}-[A-Z]+-\d{3}\b")
FEATURE_ID_IN_DOC = re.compile(r"\bF-[A-Z]+-\d{3}\b")


# ---------------------------------------------------------------- 로딩
def _no_dup_pairs(pairs):
    keys = [k for k, _ in pairs]
    dups = [k for k, n in Counter(keys).items() if n > 1]
    if dups:
        raise ValueError(f"JSON 안에 중복 키: {', '.join(dups)}")
    return dict(pairs)


def load_map() -> dict:
    return json.loads(MAP.read_text(encoding="utf-8"), object_pairs_hook=_no_dup_pairs)


def repo_files() -> list[str]:
    out = subprocess.run(["git", "ls-files", "--cached", "--others", "--exclude-standard"],
                         cwd=ROOT, capture_output=True, text=True, encoding="utf-8", check=True).stdout
    return [line.strip() for line in out.splitlines() if line.strip()]


def match(path: str, pattern: str) -> bool:
    path = path.replace("\\", "/")
    if pattern.endswith("/**"):
        return path.startswith(pattern[:-3] + "/")
    if "/" not in pattern:  # 파일 이름 패턴(*.md)은 어느 폴더든 적용
        return fnmatch.fnmatch(path.rsplit("/", 1)[-1], pattern)
    return fnmatch.fnmatch(path, pattern)


# ---------------------------------------------------------------- 검증
def check(m: dict) -> tuple[list[str], list[str]]:
    errors, warns = [], []
    domains, types = set(m["approved_domains"]), set(m["approved_types"])
    retired = set(m.get("retired_ids", []))
    features, tests = m["features"], m["tests"]
    files = repo_files()

    # V-2·V-3 형식·사전
    for fid in features:
        mt = FEATURE_RE.match(fid)
        if not mt:
            errors.append(f"[형식] 기능 ID 형식 위반: {fid}")
        elif mt.group(1) not in domains:
            errors.append(f"[사전] 승인되지 않은 도메인: {fid}")
    for tid, t in tests.items():
        mt = TEST_RE.match(tid)
        if not mt:
            errors.append(f"[형식] 테스트 ID 형식 위반: {tid}")
            continue
        if mt.group(1) not in domains:
            errors.append(f"[사전] 승인되지 않은 도메인: {tid}")
        if mt.group(3) not in types:
            errors.append(f"[사전] 승인되지 않은 TYPE: {tid}")
        if t.get("type") != mt.group(3):
            errors.append(f"[형식] type 필드({t.get('type')})와 ID의 TYPE이 다름: {tid}")
        rep = f"F-{mt.group(1)}-{mt.group(2)}"
        if rep not in t.get("features", []):
            errors.append(f"[형식] 테스트 ID 앞부분({rep})이 대상 기능 목록에 없음: {tid}")

    # V-4 중복(전체 ID 공간) — JSON 키 중복은 로딩에서 이미 차단
    # 삭제 ID 재사용
    for i in retired & (set(features) | set(tests)):
        errors.append(f"[삭제 ID 재사용] {i}")

    # V-5 끊어진 참조 · N:M 양방향 일치
    for fid, f in features.items():
        if f.get("status") != "active":
            errors.append(f"[상태] features에는 active만 둔다(삭제는 retired_ids로 이동): {fid}")
        if not f.get("tests"):
            errors.append(f"[누락] 테스트가 연결되지 않은 기능: {fid}")
        for tid in f.get("tests", []):
            if tid not in tests:
                errors.append(f"[끊어진 참조] {fid} → 없는 테스트 {tid}")
            elif fid not in tests[tid]["features"]:
                errors.append(f"[N:M 불일치] {fid}는 {tid}를 가리키지만 {tid}는 {fid}를 가리키지 않음")
        for dep in f.get("depends_on", []):
            if dep not in features:
                errors.append(f"[끊어진 참조] {fid}.depends_on → 없는 기능 {dep}")
    for tid, t in tests.items():
        if not t.get("features"):
            errors.append(f"[누락] 기능이 연결되지 않은 테스트: {tid}")
        for fid in t.get("features", []):
            if fid not in features:
                errors.append(f"[끊어진 참조] {tid} → 없는 기능 {fid}")
            elif tid not in features[fid]["tests"]:
                errors.append(f"[N:M 불일치] {tid}는 {fid}를 가리키지만 {fid}는 {tid}를 가리키지 않음")

    # V-8 소스 경로 존재
    for fid, f in features.items():
        if not f.get("code"):
            errors.append(f"[누락] 코드 경로가 없는 기능: {fid}")
        for pat in f.get("code", []):
            if not any(match(x, pat) for x in files):
                errors.append(f"[끊어진 경로] {fid} code → 존재하지 않음: {pat}")
    for pat in m["common"]["paths"]:
        if not any(match(x, pat) for x in files):
            warns.append(f"[공통 경로 미존재] 아직 없는 파일/폴더(생성 예정이면 정상): {pat}")

    # 테스트 파일 · 구현 상태
    code_ids: dict[str, set[str]] = {}
    for py in (ROOT / "tests").rglob("*.py"):
        rel = py.relative_to(ROOT).as_posix()
        for tid in TEST_ID_IN_CODE.findall(py.read_text(encoding="utf-8")):
            code_ids.setdefault(tid, set()).add(rel)
    for tid, t in tests.items():
        st, path = t.get("status"), t.get("file", "")
        exists = (ROOT / path).is_file()
        if st == "implemented":
            if not exists:
                errors.append(f"[끊어진 경로] 구현됨인데 테스트 파일 없음: {tid} → {path}")
            elif path not in code_ids.get(tid, set()):
                errors.append(f"[끊어진 참조] {path} 안에 {tid}가 없음")
        elif st == "planned":
            if tid in code_ids:
                warns.append(f"[상태] 코드에 {tid}가 있음 → status를 implemented로 바꿀 것")
        else:
            errors.append(f"[상태] status는 planned|implemented: {tid}")
    for tid, paths in code_ids.items():
        if tid not in tests:
            errors.append(f"[미등록] 매핑에 없는 테스트 ID가 코드에 있음: {tid} ({', '.join(sorted(paths))})")
    planned = sum(1 for t in tests.values() if t.get("status") == "planned")
    if planned:
        warns.append(f"[미구현] 계획 상태 테스트 {planned}개 (5단계 테스트 구축 전)")

    # 체크리스트와 기능 목록 동기화
    if CHECKLIST.exists():
        doc_ids = set(re.findall(r"^\|\s*(?:★\s*)?(F-[A-Z]+-\d{3})\s*\|", CHECKLIST.read_text(encoding="utf-8"), re.M))
        for fid in sorted(doc_ids - set(features)):
            errors.append(f"[동기화] 체크리스트에만 있는 기능: {fid}")
        for fid in sorted(set(features) - doc_ids):
            errors.append(f"[동기화] 매핑에만 있는 기능: {fid}")

    # FEATURE_MAP.md 동기화
    if not MD.exists() or MD.read_text(encoding="utf-8") != render_md(m):
        errors.append("[동기화] docs/FEATURE_MAP.md가 feature-map.json과 다름 → --write-md 실행")

    # Frozen Checks
    if FROZEN.exists():
        lock = json.loads(FROZEN.read_text(encoding="utf-8"))
        for rel, digest in lock["files"].items():
            p = ROOT / rel
            if not p.is_file():
                errors.append(f"[Frozen] 잠긴 파일이 사라짐: {rel}")
            elif sha256(p) != digest:
                errors.append(f"[Frozen] 잠긴 파일이 바뀜(기대값 변경 금지 — 사람 승인 필요): {rel}")
        for tid in lock.get("test_ids", []):
            if tid not in tests:
                errors.append(f"[Frozen] 기준점에 있던 테스트 ID가 매핑에서 사라짐: {tid}")
    else:
        warns.append("[Frozen] 잠금 파일 없음 — 기준점 커밋 때 --freeze로 생성")
    return errors, warns


# ---------------------------------------------------------------- 영향 범위
def affected(m: dict, changed: list[str]) -> dict:
    features, tests = m["features"], m["tests"]
    res = {"full_regression": False, "reasons": [], "features": set(), "ignored": [], "unmapped": []}
    for path in changed:
        path = path.replace("\\", "/")
        if any(match(path, p) for p in m["common"]["paths"]):
            res["full_regression"] = True
            res["reasons"].append(f"공통 의존성 변경: {path}")
            continue
        hit = {fid for fid, f in features.items() if any(match(path, p) for p in f["code"])}
        hit |= {fid for t in tests.values() if t.get("file") == path for fid in t["features"]}
        if hit:
            res["features"] |= hit
        elif any(match(path, p) for p in m["ignored"]["paths"]):
            res["ignored"].append(path)
        else:
            res["unmapped"].append(path)
            if path.startswith(("bakerydemo/", "tests/")):
                res["full_regression"] = True
                res["reasons"].append(f"매핑에 없는 앱/테스트 파일(안전하게 전체 회귀): {path}")
    # 간접 영향: depends_on 역방향 전파
    frontier = set(res["features"])
    while frontier:
        nxt = {fid for fid, f in features.items() if set(f.get("depends_on", [])) & frontier} - res["features"]
        res["features"] |= nxt
        frontier = nxt
    if res["full_regression"]:
        res["features"] = set(features)
    tids = sorted({tid for fid in res["features"] for tid in features[fid]["tests"]})
    res["tests"] = tids
    res["test_files"] = sorted({tests[t]["file"] for t in tids})
    res["features"] = sorted(res["features"])
    py = r".\.venv\Scripts\python.exe -m pytest"
    if res["full_regression"]:
        res["command"] = py
    elif tids:
        res["command"] = f'{py} {" ".join(res["test_files"])} -k "{" or ".join(tids)}"'
    else:
        res["command"] = "(실행할 테스트 없음)"
    return res


# ---------------------------------------------------------------- 문서 생성
def render_md(m: dict) -> str:
    F, T = m["features"], m["tests"]
    L = ["# 기능-코드-테스트 매핑 구조도 (FEATURE_MAP)",
         "- 작성일: 자동 생성 (`tools/check_traceability.py --write-md`) — 직접 고치지 말고 `docs/feature-map.json`을 고친다",
         f"- 관련 ID: {min(F)} 외 기능 {len(F)}개 · 테스트 {len(T)}개",
         "- 상태: 확정 (테스트 ID는 status로 계획/구현 구분)", "",
         "## 1. 읽는 법", "",
         "- **Capability = 기능 ID.** 기능마다 URL → 코드(모델·뷰·템플릿·정적 파일) → 테스트 ID를 잇는다.",
         "- 기능 ↔ 테스트는 N:M이다. 한 테스트가 여러 기능을 지키면 양쪽 표에 모두 나온다.",
         "- 간접 영향(depends_on): A가 B에 의존하면 B의 코드가 바뀔 때 A의 테스트도 돈다.",
         "- 공통 의존성(§3)이 바뀌면 영향 범위 조회 없이 **전체 회귀**를 돌린다.",
         "- 조회: `.\\.venv\\Scripts\\python.exe tools\\check_traceability.py --affected --git-diff HEAD`", "",
         "## 2. 기능(Capability)별 매핑", ""]
    by_dom: dict[str, list[str]] = {}
    for fid in F:
        by_dom.setdefault(fid.split("-")[1], []).append(fid)
    for dom in m["approved_domains"]:
        if dom not in by_dom:
            continue
        L += [f"### {dom}", "", "| 기능 ID | 기능 | URL | 코드 | 테스트 ID (상태) | 간접 의존 |", "|---|---|---|---|---|---|"]
        for fid in by_dom[dom]:
            f = F[fid]
            star = "★ " if f.get("critical") else ""
            code = "<br>".join(f"`{c}`" for c in f["code"])
            urls = "<br>".join(f"`{u}`" for u in f["urls"])
            ts = "<br>".join(f"{t} ({T.get(t, {}).get('status', '없는 테스트')})" for t in f["tests"])
            dep = ", ".join(f.get("depends_on", [])) or "—"
            L.append(f"| {star}{fid} | {f['title']} | {urls} | {code} | {ts} | {dep} |")
        L.append("")
    L += ["## 3. 공통 의존성 — 변경 시 전체 회귀", "", m["common"]["description"], ""]
    L += [f"- `{p}`" for p in m["common"]["paths"]]
    L += ["", "## 4. 무시 경로 — 테스트를 트리거하지 않음", ""]
    notes = m["ignored"].get("notes", {})
    L += [f"- `{p}`" + (f" — {notes[p]}" if p in notes else "") for p in m["ignored"]["paths"]]
    L += ["", "## 5. 테스트별 매핑 (역방향)", "", "| 테스트 ID | TYPE | 대상 기능 | 파일 | 상태 | 비고 |", "|---|---|---|---|---|---|"]
    for tid, t in T.items():
        L.append(f"| {tid} | {t.get('type', '')} | {', '.join(t.get('features', []))} | `{t.get('file', '')}` | {t.get('status', '')} | {t.get('note', '')} |")
    L += ["", "## 6. 삭제된 ID (재사용 금지)", ""]
    L += [f"- {i}" for i in m.get("retired_ids", [])] or ["- (없음)"]
    L += ["", "## 7. Frozen Checks (검증 방화벽)", "",
          "- 기준점 커밋(`baseline-tests` 태그) 때 사람 승인 후 `--freeze`를 실행하면 `docs/frozen-checks.lock.json`에 `tests/**/*.py`(`tests/support/compat.py` 제외)·`tests/fixtures/**`의 해시와 테스트 ID 목록이 잠긴다.",
          "- 이후 잠긴 파일이 바뀌거나 테스트 ID가 사라지면 검증이 실패한다 → 기대값(Assertion) 임의 수정을 기계적으로 막는다.",
          "- 잠금을 풀거나 다시 만드는 것은 사람 승인 사항이다. 새 테스트 **추가**는 잠금에 걸리지 않는다(새 파일).", ""]
    return "\n".join(L)


def sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def freeze(m: dict) -> None:
    # 버전별 import를 모으는 compat.py는 Phase 2 hop마다 수정이 허용되므로 잠금에서 뺀다(2026-12-15 사용자 승인, (a)안).
    files = sorted(p for p in (ROOT / "tests").rglob("*") if p.is_file() and (p.suffix == ".py" or "fixtures" in p.parts)
                   and p.relative_to(ROOT).as_posix() not in FREEZE_EXCLUDE)
    lock = {"files": {p.relative_to(ROOT).as_posix(): sha256(p) for p in files},
            "test_ids": sorted(t for t, v in m["tests"].items() if v.get("status") == "implemented")}
    FROZEN.write_text(json.dumps(lock, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(f"잠금: 파일 {len(lock['files'])}개, 테스트 ID {len(lock['test_ids'])}개 → {FROZEN.relative_to(ROOT)}")


# ---------------------------------------------------------------- main
def main() -> int:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--write-md", action="store_true")
    ap.add_argument("--freeze", action="store_true")
    ap.add_argument("--affected", nargs="*", metavar="FILE")
    ap.add_argument("--git-diff", nargs="?", const="HEAD", metavar="REF")
    ap.add_argument("--json", action="store_true", help="--affected 결과를 JSON으로 출력")
    a = ap.parse_args()
    try:
        m = load_map()
    except ValueError as e:
        print(f"ERROR {e}")
        return 1

    if a.write_md:
        MD.write_text(render_md(m), encoding="utf-8", newline="\n")
        print(f"생성: {MD.relative_to(ROOT)}")
        return 0
    if a.freeze:
        freeze(m)
        return 0
    if a.affected is not None:
        changed = list(a.affected)
        if a.git_diff:
            out = subprocess.run(["git", "diff", "--name-only", a.git_diff], cwd=ROOT, capture_output=True,
                                 text=True, encoding="utf-8", check=True).stdout
            untracked = subprocess.run(["git", "ls-files", "--others", "--exclude-standard"], cwd=ROOT,
                                       capture_output=True, text=True, encoding="utf-8", check=True).stdout
            changed += out.split() + untracked.split()
        r = affected(m, changed)
        if a.json:
            print(json.dumps(r, ensure_ascii=False, indent=2))
            return 0
        print(f"변경 파일 {len(changed)}개 → 전체 회귀: {'예' if r['full_regression'] else '아니오'}")
        for x in r["reasons"]:
            print(f"  - {x}")
        print(f"영향 기능 {len(r['features'])}개: {', '.join(r['features']) or '없음'}")
        print(f"실행할 테스트 {len(r['tests'])}개: {', '.join(r['tests']) or '없음'}")
        if r["unmapped"]:
            print(f"매핑 없는 파일: {', '.join(r['unmapped'])}")
        print(f"명령: {r['command']}")
        return 0

    errors, warns = check(m)
    for w in warns:
        print(f"WARN  {w}")
    for e in errors:
        print(f"ERROR {e}")
    print(f"[매핑 검증] 기능 {len(m['features'])}개 · 테스트 {len(m['tests'])}개 · 오류 {len(errors)} · 경고 {len(warns)}")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
