from dataclasses import dataclass
from typing import Any


@dataclass(frozen=True)
class EvalSuiteQdto:
    payload: dict[str, Any]

    def to_payload(self) -> dict[str, Any]:
        return self.payload
