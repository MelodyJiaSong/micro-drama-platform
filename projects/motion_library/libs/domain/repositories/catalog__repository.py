from typing import Protocol

from libs.domain.entities.catalog__entity import CatalogEntity


class CatalogRepository(Protocol):
    def load(self) -> CatalogEntity: ...
    def save(self, catalog: CatalogEntity) -> None: ...
