from dataclasses import dataclass

@dataclass(frozen=True)
class WorkspaceQdto:
    data: dict

@dataclass(frozen=True)
class WorkspaceCdto:
    data: dict

