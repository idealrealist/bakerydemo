"""파라미터 케이스의 공통 데이터 구조 (docs/TEST_STANDARDS.md §4.1)."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

KINDS = {"normal", "boundary_below", "boundary_above", "invalid", "missing", "permission"}


@dataclass(frozen=True)
class Case:
    tid: str                                  # 테스트 ID T-{DOMAIN}-{NNN}-{TYPE}-{NNN}
    kind: str                                 # KINDS 중 하나
    when: dict[str, Any]                      # 요청: path, query, method, data
    then: dict[str, Any]                      # 기대 결과: status, location, contains, ...
    given: dict[str, Any] = field(default_factory=dict)  # 준비 데이터(factory 인자 등)
    note: str = ""                            # 선정 근거 한 줄

    def __post_init__(self):
        if self.kind not in KINDS:
            raise ValueError(f"{self.tid}: 알 수 없는 kind {self.kind}")


def ids(cases):
    """parametrize의 ids — 항상 테스트 ID."""
    return [c.tid for c in cases]
