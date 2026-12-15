"""공통 요청·검증 함수. 외부 관측(HTTP 상태·리다이렉트·HTML·JSON·DB 행 수)만 본다."""
from __future__ import annotations

import json
from urllib.parse import urlencode

from bs4 import BeautifulSoup


def request(client, when: dict):
    """Case.when → test Client 요청."""
    method = when.get("method", "get").lower()
    path = when["path"]
    query = when.get("query")
    if method == "get":
        if query:
            path = f"{path}?{urlencode(query)}"
        return client.get(path, follow=when.get("follow", False))
    return client.post(path, data=when.get("data", {}), follow=when.get("follow", False))


def soup(resp) -> BeautifulSoup:
    return BeautifulSoup(resp.content, "html5lib")


def text(el) -> str:
    """공백을 하나로 접은 화면 글자."""
    return " ".join(el.get_text(" ").split()) if el is not None else ""


def h1(resp) -> str:
    return text(soup(resp).find("h1"))


def page_text(resp) -> str:
    """화면 글자 두 가지 — 요소 경계마다 공백을 넣은 것과 넣지 않은 것(<b> 등 인라인 태그 사이 공백 차이 흡수)."""
    root = soup(resp).body or soup(resp)
    return text(root) + "\n" + " ".join(root.get_text().split())


def assert_response(resp, then: dict):
    """Case.then 공통 검증. 쓰인 키만 본다."""
    if "status" in then:
        assert resp.status_code == then["status"], f"상태 코드 {resp.status_code} ≠ 기대 {then['status']}"
    if "location" in then:
        loc = resp.headers.get("Location", "")
        assert loc.endswith(then["location"]), f"리다이렉트 위치 {loc!r} ≠ 기대 …{then['location']!r}"
    if "h1" in then:
        assert h1(resp) == then["h1"], f"h1 {h1(resp)!r} ≠ 기대 {then['h1']!r}"
    if "contains" in then:
        body = page_text(resp)
        for t in then["contains"]:
            assert t in body, f"화면에 {t!r} 없음"
    if "not_contains" in then:
        body = page_text(resp)
        for t in then["not_contains"]:
            assert t not in body, f"화면에 {t!r} 있음(없어야 함)"
    if "raw_not_contains" in then:
        raw = resp.content.decode("utf-8", "replace")
        for t in then["raw_not_contains"]:
            assert t not in raw, f"응답 원문에 {t!r} 있음(없어야 함)"
    if "count" in then:
        for selector, n in then["count"].items():
            got = len(soup(resp).select(selector))
            assert got == n, f"{selector} 개수 {got} ≠ 기대 {n}"
    if "json_keys" in then:
        data = resp.json()
        for k in then["json_keys"]:
            assert k in data, f"JSON에 {k!r} 키 없음"
    if "json" in then:
        assert resp.json() == then["json"], f"JSON {resp.json()!r} ≠ 기대 {then['json']!r}"
    if "total_count" in then:
        got = resp.json()["meta"]["total_count"]
        assert got == then["total_count"], f"total_count {got} ≠ 기대 {then['total_count']}"
    if "items" in then:
        got = len(resp.json()["items"])
        assert got == then["items"], f"items {got}개 ≠ 기대 {then['items']}개"


def shape(value):
    """JSON 값의 키 구조(값 제외). dict는 키→구조, list는 첫 원소 구조."""
    if isinstance(value, dict):
        return {k: shape(v) for k, v in sorted(value.items())}
    if isinstance(value, list):
        return [shape(value[0])] if value else []
    return type(value).__name__


def assert_json_shape(resp, snapshot_path):
    """응답 JSON의 키 구조가 기준 스냅샷과 같은지 본다(값은 비교하지 않는다).

    기준 스냅샷은 레거시(기준점)에서 한 번만 BAKERY_WRITE_SNAPSHOTS=1로 만들고, 이후 Frozen lock으로 잠근다.
    """
    import os

    if os.environ.get("BAKERY_WRITE_SNAPSHOTS") == "1":
        with open(snapshot_path, "w", encoding="utf-8", newline="\n") as f:
            json.dump(shape(resp.json()), f, ensure_ascii=False, indent=2, sort_keys=True)
            f.write("\n")
    with open(snapshot_path, encoding="utf-8") as f:
        expected = json.load(f)
    got = shape(resp.json())
    assert got == expected, f"JSON 키 구조가 기준과 다름\n기대: {expected}\n실제: {got}"
