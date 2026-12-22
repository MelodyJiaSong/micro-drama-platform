from libs.application.dtos.catalog__dto import CatalogQdto
from libs.domain.entities.catalog__entity import CatalogEntity
from libs.infrastructure.daos.catalog__dao import CatalogDao


class CatalogMapper:
    def to_entity(self, dao: CatalogDao) -> CatalogEntity:
        return CatalogEntity(dao.sources, dao.clips, dao.motions)

    def to_dao(self, entity: CatalogEntity) -> CatalogDao:
        return CatalogDao(entity.sources, entity.clips, entity.motions)

    def to_qdto(self, entity: CatalogEntity) -> CatalogQdto:
        statuses: dict[str, int] = {}
        for motion in entity.motions:
            statuses[motion["status"]] = statuses.get(motion["status"], 0) + 1
        pending = sum(item["qc"]["visual"] == "pending" for item in entity.motions)
        return CatalogQdto(len(entity.sources), len(entity.clips), len(entity.motions), statuses, pending)
